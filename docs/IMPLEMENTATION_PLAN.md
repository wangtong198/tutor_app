# 小学生学习辅导 AI 系统 - 实施计划

## Phase 1: 核心框架搭建（1 周）

### 步骤 1.1：环境准备
**目标：** 搭建本地开发环境

```bash
# 1. 创建项目目录
mkdir tutor-app && cd tutor-app

# 2. 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. 安装核心依赖
pip install langgraph langchain langchain-community
pip install langchain-chroma sentence-transformers
pip install gradio sqlite3
pip install arize-phoenix openinference-instrumentation-langchain
```

**依赖清单：**
```txt
langgraph>=0.2.0
langchain>=0.3.0
langchain-community>=0.3.0
langchain-chroma>=0.1.0
sentence-transformers>=2.2.0
gradio>=4.0.0
arize-phoenix>=4.0.0
openinference-instrumentation-langchain>=0.1.0
```

---

### 步骤 1.2：构建 Mock 数据
**目标：** 准备初始数据用于测试

#### 1.2.1 题库数据（mock_data/questions.json）
```json
[
  {
    "id": "math_001",
    "subject": "数学",
    "grade": "三年级",
    "question": "小明有 5 个苹果，吃了 2 个，还剩几个？",
    "answer": "3",
    "knowledge_points": ["减法", "应用题"],
    "difficulty": "简单"
  },
  {
    "id": "math_002",
    "subject": "数学",
    "grade": "四年级",
    "question": "一个长方形的长是 8 厘米，宽是 5 厘米，周长是多少？",
    "answer": "26",
    "knowledge_points": ["长方形", "周长公式"],
    "difficulty": "中等"
  },
  {
    "id": "chinese_001",
    "subject": "语文",
    "grade": "二年级",
    "question": "请解释词语：五彩缤纷",
    "answer": "形容颜色繁多，非常好看",
    "knowledge_points": ["词语理解"],
    "difficulty": "简单"
  }
]
```

#### 1.2.2 知识点讲解素材（mock_data/knowledge_base.json）
```json
[
  {
    "id": "kb_001",
    "knowledge_point": "减法",
    "explanation": "减法就是从一个数中拿走一部分，看看还剩多少。比如你有 5 个糖果，吃了 2 个，就是用 5 减去 2。",
    "example": "5 - 2 = 3，表示从 5 里面拿走 2，还剩 3。",
    "guiding_questions": [
      "如果你有 5 个玩具，送给朋友 2 个，你觉得还剩几个呢？",
      "我们一起数数看，5、4、3... 对不对？"
    ]
  },
  {
    "id": "kb_002",
    "knowledge_point": "长方形周长",
    "explanation": "长方形有 4 条边，周长就是这 4 条边加起来的长度。公式是：周长 = (长 + 宽) × 2",
    "example": "如果长是 8，宽是 5，那周长 = (8 + 5) × 2 = 26",
    "guiding_questions": [
      "你知道长方形有几条边吗？",
      "如果你沿着长方形走一圈，走过的距离就是周长哦！"
    ]
  }
]
```

#### 1.2.3 教学 Prompt 模板（mock_data/teaching_prompts.json）
```json
{
  "system_prompt": "你是一位有耐心的小学老师，擅长用启发式教学方法帮助学生理解知识。你的目标是引导学生思考，而不是直接给出答案。",
  
  "explanation_template": {
    "role": "你需要讲解这道题目，但不能直接告诉学生答案。",
    "structure": [
      "1. 先理解题意：用简单的话复述题目",
      "2. 找关键信息：题目中告诉了我们什么？",
      "3. 思考方法：我们可以用什么方法来解决？",
      "4. 引导提问：提出 1-2 个引导性问题，帮助学生自己想出答案",
      "5. 鼓励尝试：鼓励学生自己计算或思考"
    ],
    "constraints": [
      "❌ 不能直接说出最终答案",
      "❌ 不能完整展示计算过程",
      "✅ 要用儿童化语言",
      "✅ 要结合生活实例"
    ]
  },
  
  "few_shot_examples": [
    {
      "question": "小红有 10 支铅笔，用掉了 3 支，还剩几支？",
      "bad_response": "答案是 7 支。计算过程：10 - 3 = 7。",
      "good_response": "我们一起来看这道题！\n\n📖 题目说什么：小红原来有 10 支铅笔，用掉了 3 支。\n\n🤔 这里的关键词是'用掉'，也就是变少了。当东西变少的时候，我们用什么方法呢？对，是减法！\n\n💡 我有个问题想问你：如果你有 10 个苹果，吃掉 3 个，你会怎么算还剩几个呢？\n\n你可以试着在纸上写出算式，然后告诉我你的答案！"
    }
  ]
}
```

#### 1.2.4 安全词库（mock_data/safety_rules.json）
```json
{
  "blocked_keywords": [
    "暴力", "血腥", "色情", "政治", "赌博"
  ],
  
  "output_validation_rules": [
    {
      "rule": "check_direct_answer",
      "description": "检查是否直接给出了答案",
      "pattern": "答案是|结果是|等于\\s*\\d+|= \\d+$",
      "action": "重新生成，增加引导性"
    },
    {
      "rule": "check_calculation_steps",
      "description": "检查是否完整展示了计算步骤",
      "pattern": "第一步.*第二步.*第三步",
      "action": "简化步骤，改为提问"
    }
  ]
}
```

---

### 步骤 1.3：实现 LangGraph 工作流
**目标：** 构建核心辅导流程

#### 1.3.1 定义 State（state.py）
```python
from typing import TypedDict, Annotated, Sequence
from operator import add

class TutorState(TypedDict):
    """辅导会话的状态"""
    # 输入
    question: str                    # 学生提问的题目或问题
    student_id: str                  # 学生 ID
    
    # 中间过程
    question_type: str               # 题目类型：数学/语文/英语
    knowledge_points: list[str]      # 相关知识点
    retrieved_materials: list[dict]  # 检索到的教学素材
    
    # 输出
    explanation: str                 # 生成的讲解内容
    guiding_questions: list[str]     # 引导性问题
    
    # 元数据
    messages: Annotated[Sequence[str], add]  # 处理日志
    error: str | None                # 错误信息
```

#### 1.3.2 实现核心节点（nodes.py）
```python
from langchain_core.prompts import ChatPromptTemplate
from langchain_chroma import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
import re

class TutorNodes:
    def __init__(self, llm, vectorstore: Chroma):
        self.llm = llm
        self.vectorstore = vectorstore
        
    def classify_question(self, state: TutorState) -> dict:
        """分类节点：判断题目类型"""
        question = state["question"]
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", "你是一个题目分类专家。判断下面的题目属于：数学、语文、英语中的哪一类。只回答类别名称。"),
            ("user", "{question}")
        ])
        
        chain = prompt | self.llm
        result = chain.invoke({"question": question})
        
        # 简单的关键词分类（作为备份）
        if "数学" in result.content or any(char.isdigit() for char in question):
            q_type = "数学"
        elif "解释" in question or "什么意思" in question:
            q_type = "语文"
        else:
            q_type = result.content.strip()
        
        return {
            "question_type": q_type,
            "messages": [f"✓ 题目分类：{q_type}"]
        }
    
    def retrieve_knowledge(self, state: TutorState) -> dict:
        """检索节点：从向量库中查找相关教学素材"""
        question = state["question"]
        
        # 向量检索
        docs = self.vectorstore.similarity_search(question, k=2)
        
        materials = []
        knowledge_points = []
        for doc in docs:
            materials.append({
                "content": doc.page_content,
                "metadata": doc.metadata
            })
            if "knowledge_point" in doc.metadata:
                knowledge_points.append(doc.metadata["knowledge_point"])
        
        return {
            "retrieved_materials": materials,
            "knowledge_points": knowledge_points,
            "messages": [f"✓ 检索到 {len(materials)} 条相关素材"]
        }
    
    def generate_explanation(self, state: TutorState) -> dict:
        """生成节点：创建启发式讲解"""
        question = state["question"]
        materials = state.get("retrieved_materials", [])
        q_type = state.get("question_type", "通用")
        
        # 构建上下文
        context = "\n".join([m["content"] for m in materials[:2]])
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", """你是一位有耐心的小学老师，擅长用启发式教学方法帮助学生理解知识。

**重要规则：**
1. ❌ 绝对不能直接告诉学生答案
2. ❌ 不能完整展示计算步骤
3. ✅ 要用儿童化语言（适合小学生理解）
4. ✅ 要提出引导性问题，帮助学生自己思考
5. ✅ 可以举生活中的例子

**回答结构：**
1. 理解题意（用简单的话复述）
2. 找关键信息
3. 思考方法提示
4. 提出 1-2 个引导性问题

相关知识点参考：
{context}
"""),
            ("user", "题目：{question}\n\n请按照上述要求给出讲解。")
        ])
        
        chain = prompt | self.llm
        result = chain.invoke({
            "question": question,
            "context": context if context else "（无相关素材）"
        })
        
        explanation = result.content
        
        # 提取引导性问题（简单正则）
        guiding_questions = re.findall(r'[？?]([^？?。！\n]+[？?])', explanation)
        
        return {
            "explanation": explanation,
            "guiding_questions": guiding_questions[:2],
            "messages": [f"✓ 生成讲解（{len(explanation)} 字）"]
        }
    
    def validate_output(self, state: TutorState) -> dict:
        """质量检查节点：确保没有直接给出答案"""
        explanation = state["explanation"]
        
        # 检查是否包含"答案是"等直接给出答案的模式
        forbidden_patterns = [
            r'答案是\s*\d+',
            r'结果是\s*\d+',
            r'=\s*\d+\s*$',
            r'正确答案：',
        ]
        
        for pattern in forbidden_patterns:
            if re.search(pattern, explanation):
                return {
                    "error": "⚠️  检测到直接给出答案，需要重新生成",
                    "messages": ["✗ 质量检查未通过"]
                }
        
        return {
            "error": None,
            "messages": ["✓ 质量检查通过"]
        }
```

#### 1.3.3 构建 Graph（graph.py）
```python
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.sqlite import SqliteSaver
from .state import TutorState
from .nodes import TutorNodes

def create_tutor_graph(llm, vectorstore):
    """创建辅导 Agent 的 LangGraph"""
    
    # 初始化节点
    nodes = TutorNodes(llm, vectorstore)
    
    # 创建 Graph
    builder = StateGraph(TutorState)
    
    # 添加节点
    builder.add_node("classify", nodes.classify_question)
    builder.add_node("retrieve", nodes.retrieve_knowledge)
    builder.add_node("generate", nodes.generate_explanation)
    builder.add_node("validate", nodes.validate_output)
    
    # 定义流程
    builder.add_edge(START, "classify")
    builder.add_edge("classify", "retrieve")
    builder.add_edge("retrieve", "generate")
    builder.add_edge("generate", "validate")
    
    # 条件边：如果验证失败，重新生成
    def check_validation(state: TutorState) -> str:
        if state.get("error"):
            return "generate"  # 重新生成
        return END
    
    builder.add_conditional_edges(
        "validate",
        check_validation,
        {
            "generate": "generate",
            END: END
        }
    )
    
    # 配置持久化（SqliteSaver）
    checkpointer = SqliteSaver.from_conn_string("tutor_checkpoints.db")
    
    # 编译
    graph = builder.compile(checkpointer=checkpointer)
    
    return graph
```

---

### 步骤 1.4：集成本地模型和向量库
**目标：** 连接本地 LLM 和嵌入模型

#### 1.4.1 配置本地 LLM（config.py）
```python
from langchain_community.llms import OpenAI  # 或使用 Ollama
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_chroma import Chroma
import os

class Config:
    """配置类"""
    
    # 本地 LLM 配置（假设你使用 OpenAI 兼容接口）
    LOCAL_LLM_BASE_URL = os.getenv("LOCAL_LLM_URL", "http://localhost:8000/v1")
    LOCAL_LLM_API_KEY = "dummy"  # 本地部署可以用任意值
    LOCAL_LLM_MODEL = os.getenv("LOCAL_LLM_MODEL", "qwen2.5")
    
    # 嵌入模型配置
    EMBEDDING_MODEL = "BAAI/bge-small-zh-v1.5"
    
    # 数据路径
    MOCK_DATA_DIR = "./mock_data"
    CHROMA_PERSIST_DIR = "./chroma_db"
    SQLITE_DB_PATH = "./tutor_checkpoints.db"

def init_llm():
    """初始化本地 LLM"""
    from langchain_openai import ChatOpenAI
    
    return ChatOpenAI(
        base_url=Config.LOCAL_LLM_BASE_URL,
        api_key=Config.LOCAL_LLM_API_KEY,
        model=Config.LOCAL_LLM_MODEL,
        temperature=0.7
    )

def init_embeddings():
    """初始化嵌入模型（本地）"""
    return HuggingFaceEmbeddings(
        model_name=Config.EMBEDDING_MODEL,
        model_kwargs={'device': 'cpu'},  # 或 'cuda' 如果有 GPU
        encode_kwargs={'normalize_embeddings': True}
    )

def init_vectorstore(embeddings):
    """初始化 Chroma 向量库"""
    return Chroma(
        persist_directory=Config.CHROMA_PERSIST_DIR,
        embedding_function=embeddings
    )
```

#### 1.4.2 初始化数据（init_data.py）
```python
import json
from pathlib import Path
from langchain_core.documents import Document
from config import Config, init_embeddings, init_vectorstore

def load_mock_data():
    """加载 Mock 数据并初始化向量库"""
    data_dir = Path(Config.MOCK_DATA_DIR)
    
    # 读取知识库
    with open(data_dir / "knowledge_base.json", encoding="utf-8") as f:
        knowledge_base = json.load(f)
    
    # 读取题库
    with open(data_dir / "questions.json", encoding="utf-8") as f:
        questions = json.load(f)
    
    # 构建文档
    documents = []
    
    # 1. 知识点讲解素材
    for kb in knowledge_base:
        doc = Document(
            page_content=f"{kb['explanation']}\n\n例子：{kb['example']}",
            metadata={
                "id": kb["id"],
                "knowledge_point": kb["knowledge_point"],
                "type": "knowledge_base"
            }
        )
        documents.append(doc)
    
    # 2. 题目（用于检索相似题）
    for q in questions:
        doc = Document(
            page_content=f"题目：{q['question']}\n知识点：{', '.join(q['knowledge_points'])}",
            metadata={
                "id": q["id"],
                "subject": q["subject"],
                "grade": q["grade"],
                "type": "question"
            }
        )
        documents.append(doc)
    
    # 初始化向量库
    embeddings = init_embeddings()
    vectorstore = Chroma.from_documents(
        documents=documents,
        embedding=embeddings,
        persist_directory=Config.CHROMA_PERSIST_DIR
    )
    
    print(f"✓ 已导入 {len(documents)} 条数据到向量库")
    return vectorstore

if __name__ == "__main__":
    load_mock_data()
```

---

### 步骤 1.5：集成 Arize Phoenix
**目标：** 实现可观测性

#### 1.5.1 启动 Phoenix（docker compose.yml）
```yaml
version: '3.8'

services:
  phoenix:
    image: arizephoenix/phoenix:latest
    ports:
      - "6006:6006"
    environment:
      - PHOENIX_WORKING_DIR=/data
    volumes:
      - ./phoenix_data:/data
    restart: unless-stopped
```

启动命令：
```bash
docker compose up -d
# 访问 http://localhost:6006
```

#### 1.5.2 集成到代码（instrumentation.py）
```python
import phoenix as px
from openinference.instrumentation.langchain import LangChainInstrumentor

def setup_phoenix_tracing():
    """配置 Phoenix 追踪"""
    
    # 启动 Phoenix（如果使用 Python 启动而非 Docker）
    # session = px.launch_app()
    
    # 配置追踪到已启动的 Phoenix 服务
    px.register(
        endpoint="http://localhost:6006/v1/traces"
    )
    
    # 自动追踪 LangChain 调用
    LangChainInstrumentor().instrument()
    
    print("✓ Phoenix 追踪已启动：http://localhost:6006")

# 在 main.py 中调用
# setup_phoenix_tracing()
```

---

### 步骤 1.6：构建 Gradio 界面
**目标：** 提供简单易用的 Web 界面

#### app.py
```python
import gradio as gr
import uuid
from graph import create_tutor_graph
from config import init_llm, init_embeddings, init_vectorstore
from instrumentation import setup_phoenix_tracing

# 初始化
setup_phoenix_tracing()
llm = init_llm()
embeddings = init_embeddings()
vectorstore = init_vectorstore(embeddings)
graph = create_tutor_graph(llm, vectorstore)

def tutor_chat(question: str, student_id: str, session_state: dict):
    """处理学生提问"""
    if not student_id:
        student_id = f"student_{uuid.uuid4().hex[:8]}"
    
    # 配置 thread_id（用于持久化）
    thread_id = session_state.get("thread_id")
    if not thread_id:
        thread_id = str(uuid.uuid4())
        session_state["thread_id"] = thread_id
    
    config = {"configurable": {"thread_id": thread_id}}
    
    # 调用 Graph
    try:
        result = graph.invoke(
            {
                "question": question,
                "student_id": student_id,
                "messages": []
            },
            config=config
        )
        
        explanation = result["explanation"]
        logs = "\n".join(result.get("messages", []))
        
        return explanation, logs, session_state
    
    except Exception as e:
        return f"❌ 出错了：{str(e)}", "", session_state

# Gradio 界面
with gr.Blocks(title="小学生学习辅导 AI") as demo:
    gr.Markdown("# 🎓 小学生学习辅导 AI 助手")
    gr.Markdown("输入你的题目或问题，我会帮你理解和思考（但不会直接告诉你答案哦！）")
    
    session_state = gr.State({})
    
    with gr.Row():
        with gr.Column(scale=2):
            student_id_input = gr.Textbox(
                label="学生 ID（选填）",
                placeholder="留空自动生成"
            )
            question_input = gr.Textbox(
                label="题目或问题",
                placeholder="例如：小明有 5 个苹果，吃了 2 个，还剩几个？",
                lines=5
            )
            submit_btn = gr.Button("🚀 开始辅导", variant="primary")
        
        with gr.Column(scale=3):
            explanation_output = gr.Textbox(
                label="📖 AI 讲解",
                lines=15
            )
            logs_output = gr.Textbox(
                label="🔍 处理日志",
                lines=5
            )
    
    submit_btn.click(
        fn=tutor_chat,
        inputs=[question_input, student_id_input, session_state],
        outputs=[explanation_output, logs_output, session_state]
    )
    
    gr.Markdown("---")
    gr.Markdown("💡 **提示：** 可以在 [Phoenix](http://localhost:6006) 查看详细追踪信息")

if __name__ == "__main__":
    demo.launch(server_name="0.0.0.0", server_port=7860)
```

---

## Phase 2: 功能增强（2-3 周）

### 步骤 2.1：添加学生档案管理
- 实现 SQLite 表结构
- 记录答题历史、薄弱知识点
- 生成学习报告

### 步骤 2.2：实现 HITL（人机交互）
- 在关键节点添加 `interrupt()`
- 家长审核功能
- 通过 Gradio 展示审批界面

### 步骤 2.3：集成 OCR（拍照识别）
- 接入 PaddleOCR
- 封装为 LangChain Tool
- 增加图片上传功能

### 步骤 2.4：优化 Prompt 和质量检查
- 收集真实数据迭代 Prompt
- 增强输出验证逻辑
- A/B 测试不同讲解风格

---

## Phase 3: 生产优化（持续）

### 步骤 3.1：性能优化
- 缓存常见题目的讲解
- 批量处理向量检索
- 异步执行非关键任务

### 步骤 3.2：数据收集与迭代
- 收集用户反馈（点赞/踩）
- 分析 Phoenix 追踪数据
- 用真实题库替换 Mock 数据

### 步骤 3.3：部署与监控
- Docker 容器化
- 配置日志告警
- 定期备份数据库

---

## 验收标准（Phase 1）

### 功能测试
- [ ] 能够正确分类题目类型（数学/语文）
- [ ] 能够从向量库检索到相关素材
- [ ] 生成的讲解不直接给出答案
- [ ] 会话中断后能从 checkpoint 恢复
- [ ] Phoenix 能追踪到完整的 LLM 调用链

### 性能要求
- [ ] 单次辅导响应时间 < 10 秒
- [ ] 支持 10+ 并发用户
- [ ] 向量检索召回率 > 70%

### 用户体验
- [ ] 讲解语言适合小学生理解
- [ ] 界面操作简单（一键提交）
- [ ] 提供处理过程可见性（日志展示）

---

## 后续扩展方向

1. **多模态输入**：支持语音输入（Whisper）
2. **游戏化**：答对题目获得积分/徽章
3. **家长端**：独立的家长监控面板
4. **知识图谱**：可视化学生的知识点掌握情况
5. **离线模式**：完全本地运行（无需网络）



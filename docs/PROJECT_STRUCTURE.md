# 项目结构说明

## 📁 目录结构

```
tutor-app/
│
├── src/                          # 核心代码
│   ├── __init__.py
│   ├── config.py                 # 配置管理（LLM、向量库、数据库）
│   ├── state.py                  # LangGraph State 定义
│   ├── nodes.py                  # Graph 节点实现（分类、检索、生成、验证）
│   ├── graph.py                  # LangGraph 工作流构建
│   ├── instrumentation.py        # Arize Phoenix 追踪集成
│   └── tools.py                  # LangChain 工具（答题记录、计算器等）
│
├── scripts/                      # 工具脚本
│   ├── __init__.py
│   ├── init_data.py              # 初始化向量库数据
│   ├── test_connection.py        # 测试 LLM 连接
│   └── start_all.sh              # 一键启动脚本
│
├── mock_data/                    # Mock 数据（用于测试）
│   ├── questions.json            # 题库（7 道示例题目）
│   ├── knowledge_base.json       # 知识点讲解素材（6 个知识点）
│   └── safety_rules.json         # 安全规则和验证规则
│
├── chroma_db/                    # Chroma 向量数据库（自动生成）
│   └── [向量索引文件]
│
├── phoenix_data/                 # Phoenix 追踪数据（Docker Volume）
│   └── [追踪记录]
│
├── app.py                        # Gradio Web 应用主入口
├── requirements.txt              # Python 依赖
├── docker-compose.yml            # Phoenix 服务配置
├── env.example                   # 环境变量模板
├── tutor_checkpoints.db          # SQLite 数据库（自动生成）
│
├── README.md                     # 项目说明
├── QUICK_START.md                # 快速启动指南
├── IMPLEMENTATION_PLAN.md        # 详细实施方案
└── PROJECT_STRUCTURE.md          # 本文件
```

---

## 🔍 核心模块说明

### 1. src/config.py - 配置管理

**职责：**
- 管理环境变量
- 初始化本地 LLM（OpenAI 兼容接口）
- 初始化嵌入模型（bge-small-zh-v1.5）
- 初始化向量数据库（Chroma）

**关键函数：**
```python
init_llm()          # 返回 ChatOpenAI 实例
init_embeddings()   # 返回 HuggingFaceEmbeddings 实例
init_vectorstore()  # 返回 Chroma 实例
```

---

### 2. src/state.py - State 定义

**职责：**
- 定义 LangGraph 的状态结构

**State 字段：**
```python
TutorState = {
    "question": str,              # 学生输入的题目
    "student_id": str,            # 学生 ID
    "question_type": str,         # 题目类型（数学/语文/英语）
    "knowledge_points": list,     # 相关知识点
    "retrieved_materials": list,  # 检索到的素材
    "explanation": str,           # 生成的讲解
    "guiding_questions": list,    # 引导性问题
    "messages": Sequence[str],    # 处理日志
    "error": str | None           # 错误信息
}
```

---

### 3. src/nodes.py - Graph 节点

**职责：**
- 实现 LangGraph 工作流中的各个节点

**节点列表：**

| 节点名称 | 功能 | 输入 | 输出 |
|---------|------|------|------|
| `classify_question` | 分类题目类型 | question | question_type |
| `retrieve_knowledge` | 向量检索素材 | question | retrieved_materials |
| `generate_explanation` | 生成讲解 | question + materials | explanation |
| `validate_output` | 质量检查 | explanation | error (if any) |

**关键逻辑：**
- `generate_explanation`：使用精心设计的 Prompt，要求不直接给出答案
- `validate_output`：正则表达式检测输出是否包含直接答案

---

### 4. src/graph.py - 工作流构建

**职责：**
- 组装 LangGraph 工作流
- 配置 Checkpoint 持久化（由外部传入 checkpointer）

**流程图：**
```
START 
  ↓
classify (分类)
  ↓
retrieve (检索)
  ↓
generate (生成)
  ↓
validate (验证)
  ↓
[if error] → generate (重新生成)
  ↓
END
```

**持久化：**
- 使用从 `app.py` 传入的 `SqliteSaver` 实例
- 支持会话中断后恢复（Durable Execution）

---

### 5. src/instrumentation.py - 可观测性

**职责：**
- 集成 Arize Phoenix 追踪
- 自动记录 LangChain 调用

**追踪内容：**
- LLM 输入/输出
- 向量检索结果
- 节点执行时间
- 错误堆栈

---

### 6. src/tools.py - 工具集

**职责：**
- 提供可选的 LangChain 工具

**工具列表：**
- `record_answer_history`：记录学生答题
- `get_student_weak_points`：分析薄弱点
- `simple_calculator`：安全计算器

---

### 7. app.py - Gradio 应用

**职责：**
- 提供 Web 界面
- 处理用户交互
- 管理会话状态

**界面功能：**
- 输入：学生 ID（可选）+ 题目
- 输出：AI 讲解 + 处理日志
- 支持会话持久化（刷新页面后继续）

---

## 🔄 数据流

### 1. 用户提问流程

```
用户输入题目
    ↓
[app.py] tutor_chat()
    ↓
[graph.py] graph.invoke()
    ↓
[节点 1] classify_question
    → 调用 LLM 分类
    → 返回 question_type
    ↓
[节点 2] retrieve_knowledge
    → 向量检索 Chroma
    → 返回 retrieved_materials
    ↓
[节点 3] generate_explanation
    → 调用 LLM 生成讲解
    → 返回 explanation
    ↓
[节点 4] validate_output
    → 正则检查
    → 如果不合格 → 回到节点 3
    ↓
返回结果给用户
```

### 2. Checkpoint 持久化

```
每个节点执行后
    ↓
SqliteSaver 写入 Checkpoint
    ↓
包含：
  - 完整 State
  - 节点名称
  - 时间戳
    ↓
如果中断
    ↓
重新调用 graph.invoke()
    ↓
从最后一个 Checkpoint 恢复
```

---

## 🗄️ 数据存储

### SQLite 数据库（tutor_checkpoints.db）

**表结构：**

1. **checkpoints**（LangGraph 自动创建）
   - thread_id: 会话 ID
   - checkpoint_id: Checkpoint ID
   - state: 序列化的 State
   - metadata: 元数据

2. **answer_history**（src/tools.py 创建）
   - id: 自增主键
   - student_id: 学生 ID
   - question: 题目
   - is_correct: 是否答对
   - timestamp: 时间戳

### Chroma 向量数据库（chroma_db/）

**存储内容：**
- 知识点讲解素材（6 条）
- 题库题目（7 条）

**元数据字段：**
- id: 唯一标识
- type: 类型（knowledge_base / question）
- knowledge_point: 知识点名称（如果适用）
- subject: 科目（如果适用）

---

## 🔌 外部依赖

### 必选依赖

1. **本地 LLM**
   - 接口：OpenAI 兼容 API
   - 推荐模型：Qwen2.5-7B, GLM-4, Llama-3
   - 部署方式：Ollama / vLLM / LM Studio

2. **嵌入模型**
   - 模型：bge-small-zh-v1.5
   - 下载：自动从 HuggingFace
   - 大小：~100MB

### 可选依赖

1. **Arize Phoenix**
   - 部署：Docker
   - 端口：6006
   - 功能：追踪和可观测性

---

## 🧪 测试与调试

### 单元测试（未实现，建议添加）

```bash
pytest tests/
```

### 组件测试

```bash
# 测试 LLM 连接
python scripts/test_connection.py

# 测试向量检索
python -c "from src.config import *; vs = init_vectorstore(init_embeddings()); print(vs.similarity_search('数学题', k=2))"
```

### 追踪调试

访问 http://localhost:6006，查看：
- 完整的 LLM 调用记录
- 向量检索结果
- 节点执行耗时

---

## 📊 性能优化建议

### 1. 缓存层

在 `src/nodes.py` 中添加 LRU 缓存：

```python
from functools import lru_cache

@lru_cache(maxsize=100)
def cached_retrieve(query: str):
    # 缓存常见问题的检索结果
    pass
```

### 2. 批量处理

如果需要处理多个学生的题目：

```python
# 使用 graph.batch() 替代多次 invoke()
results = graph.batch([
    {"question": q1, "student_id": "s1"},
    {"question": q2, "student_id": "s2"}
])
```

### 3. 异步执行

对于非关键路径（如记录答题历史）：

```python
import asyncio

async def async_record_history(...):
    # 异步写入数据库
    pass
```

---

## 🚀 部署建议

### Docker 部署

创建 `Dockerfile`：

```dockerfile
FROM python:3.10-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["python", "app.py"]
```

### 环境变量

生产环境需配置：
- `LOCAL_LLM_URL`：LLM 服务地址
- `PHOENIX_ENDPOINT`：Phoenix 地址
- `GRADIO_PORT`：应用端口

---

## 📝 后续扩展路线图

- [ ] Phase 2.1：添加 OCR 支持（PaddleOCR）
- [ ] Phase 2.2：实现 HITL（家长审核）
- [ ] Phase 2.3：学生档案系统
- [ ] Phase 3.1：语音输入（Whisper）
- [ ] Phase 3.2：知识图谱可视化
- [ ] Phase 3.3：A/B 测试框架

---

这个项目是一个完整的、可运行的 AI 辅导系统原型，所有核心功能都已实现并可本地部署。



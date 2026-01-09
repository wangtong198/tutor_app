"""LangGraph 节点实现"""
from langchain_core.prompts import ChatPromptTemplate
from langchain_chroma import Chroma
import re
from .state import TutorState
from langchain_core.messages import SystemMessage, HumanMessage
from pydantic import BaseModel, Field

class Intent(BaseModel):
    intent: str = Field(
        description="意图类型",
        enum=["learning", "casual", "other"],
        default="other"
    )
    reasoning: str = Field(description="判断理由", default="")

class QuestionType(BaseModel):
    question_type: str = Field(description="题目类型", enum=["数学", "语文", "英语"], default="通用")

class KnowledgePoint(BaseModel):
    knowledge_point: str = Field(description="知识点", default="")

class RetrievedMaterials(BaseModel):
    retrieved_materials: list[dict] = Field(description="检索到的素材", default=[])

class GuidingQuestions(BaseModel):
    guiding_questions: list[str] = Field(description="引导性问题", default=[])

class TutorNodes:
    """辅导系统的核心节点"""
    
    def __init__(self, llm, vectorstore: Chroma):
        self.llm = llm
        self.vectorstore = vectorstore
    
    def detect_intent(self, state: TutorState) -> dict:
        """意图检测节点：判断用户是否在提问学习相关的内容"""
        question = state["question"]
        
        system_message = SystemMessage(content=
            """你是一个意图识别专家。判断用户的输入是否与学习、做题、考试相关。

            分类标准：
            - "learning"：与学习、做题、知识点解释、作业、考试、教学相关的内容
            - "casual"：闲聊、问候、无关话题（如天气、游戏、娱乐等）
            - "other"：其他无法判断的内容

            只需返回分类结果，不要有其他说明。""")
        user_message = HumanMessage(content=f"用户输入：{question}")
        messages = [system_message, user_message]
        
        response = self.llm.with_structured_output(Intent).invoke(messages)
        intent = response.intent
        
        return {
            "intent": intent,
            "messages": [f"✓ 意图检测：{intent}"]
        }
        
    def classify_question(self, state: TutorState) -> dict:
        """分类节点：判断题目类型"""
        question = state["question"]
        

        system_message = SystemMessage(content="""你是一个题目分类专家。判断下面的题目属于：数学、语文、英语中的哪一类。只回答类别名称。""")
        user_message = HumanMessage(content=question)
        messages = [system_message, user_message]
        response = self.llm.with_structured_output(QuestionType).invoke(messages)
        print(f"~~~~ response: {response}")
        result = response.question_type
        print(f"~~~~ result: {result}")

        # 简单的关键词分类（作为备份）
        q_type = result.strip()
        if "数学" not in q_type and "语文" not in q_type and "英语" not in q_type:
            # 使用规则兜底
            if any(char.isdigit() for char in question) or any(kw in question for kw in ["计算", "多少", "几个"]):
                q_type = "数学"
            elif any(kw in question for kw in ["解释", "意思", "仿写", "造句"]):
                q_type = "语文"
            else:
                q_type = "通用"
        
        return {
            "question_type": q_type,
            "messages": [f"✓ 题目分类：{q_type}"]
        }
    
    def retrieve_knowledge(self, state: TutorState) -> dict:
        """检索节点：从向量库中查找相关教学素材"""
        question = state["question"]
        
        # 向量检索
        docs = self.vectorstore.similarity_search(question, k=3)
        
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
            "messages": [f"✓ 检索到 {len(materials)} 条相关素材"]
        }
    
    def chat_casual(self, state: TutorState) -> dict:
        """闲聊节点：处理闲聊话题"""
        question = state["question"]
        system_message = SystemMessage(content=
            """你非常善于陪小学生聊天，能够非常耐心地回答小学生的问题。""")
        user_message = HumanMessage(content=f"用户输入：{question}")
        messages = [system_message, user_message]
        response = self.llm.invoke(messages)
        explanation = response.content
        return {
            "explanation": explanation,
            "messages": [f"✓ 闲聊：{question}"]
        }
    
    def generate_explanation(self, state: TutorState) -> dict:
        """生成内容 - 处理所有场景（学习、闲聊、其他）"""
        question = state["question"]
        intent = state.get("intent", "other")
        
        # 根据意图选择合适的生成方法
        if intent == "learning":
            return self._generate_learning_explanation(state)
        else:  # casual 或 other
            return self._generate_casual_explanation(state)
    
    def _generate_learning_explanation(self, state: TutorState) -> dict:
        """生成学习讲解（启发式教学）"""
        question = state["question"]
        materials = state.get("retrieved_materials", [])
        
        # 构建上下文
        context = "\n\n".join([m["content"] for m in materials[:2]])
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", """你是一位有耐心的小学老师，擅长用启发式教学方法帮助学生理解知识。

**重要规则：**
1. ❌ 绝对不能直接告诉学生答案
2. ❌ 不能完整展示计算步骤（不要写出完整的计算过程）
3. ✅ 要用儿童化语言（适合小学生理解）
4. ✅ 要提出引导性问题，帮助学生自己思考
5. ✅ 可以举生活中的例子

**回答结构：**
1. 📖 理解题意（用简单的话复述题目）
2. 🔍 找关键信息（题目告诉了我们什么？）
3. 💡 思考方法提示（可以用什么方法？）
4. ❓ 提出 1-2 个引导性问题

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
        guiding_questions = []
        for line in explanation.split('\n'):
            if '?' in line or '？' in line:
                guiding_questions.append(line.strip())
        
        return {
            "explanation": explanation,
            "guiding_questions": guiding_questions[:3],
            "messages": [f"✓ 生成学习讲解（{len(explanation)} 字）"]
        }
    
    def _generate_casual_explanation(self, state: TutorState) -> dict:
        """生成闲聊或其他场景的回应（面向小学生）"""
        question = state["question"]
        intent = state.get("intent", "other")
        
        # 选择适合的 Prompt
        if intent == "casual":
            system_prompt = """你非常善于和小学生聊天，能够用儿童化、有趣的方式进行友好对话。

**回答特点：**
1. 😊 语气友好、热情、有趣
2. 🎉 善于鼓励和表扬
3. 🧒 使用小学生能理解的简单词汇
4. 💬 可以讲小故事、举有趣的例子
5. ⏱️ 回答简洁而有趣（通常 2-5 句）"""
        else:
            # other 场景 - 通用友好回应
            system_prompt = """你是一个友好、耐心的学习助手，与小学生交互。

**回答特点：**
1. 😊 语气友好、亲切
2. 🧒 使用小学生能理解的简单语言
3. 💡 尝试理解学生的真实意图
4. 🤔 如果不确定，可以礼貌地询问更多信息
5. ⏱️ 回答简洁且易懂"""
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            ("user", "{question}")
        ])
        
        result = self.llm.invoke(prompt.format_messages(question=question))
        
        explanation = result.content
        
        return {
            "explanation": explanation,
            "guiding_questions": [],
            "messages": [f"✓ 生成{intent}回应（{len(explanation)} 字）"]
        }
    
    def validate_output(self, state: TutorState) -> dict:
        """质量检查节点：仅检查学习场景，确保没有直接给出答案"""
        intent = state.get("intent", "other")
        
        # 仅对学习场景进行质量检查
        if intent != "learning":
            return {
                "error": None,
                "messages": [f"✓ {intent}场景无需质量检查"]
            }
        
        explanation = state["explanation"]
        
        # 检查是否包含"答案是"等直接给出答案的模式
        forbidden_patterns = [
            r'答案是\s*\d+',
            r'结果是\s*\d+',
            r'=\s*\d+\s*[。！]',
            r'正确答案[：:]\s*\d+',
            r'还剩\s*\d+\s*个[。！]',  # 直接说出结果
        ]
        
        violations = []
        for pattern in forbidden_patterns:
            if re.search(pattern, explanation):
                violations.append(pattern)
        
        if violations:
            return {
                "error": f"⚠️  检测到直接给出答案（匹配规则：{len(violations)} 条），需要重新生成",
                "messages": ["✗ 质量检查未通过"]
            }
        
        return {
            "error": None,
            "messages": ["✓ 学习场景质量检查通过"]
        }
    
    def handle_casual_opening(self, state: TutorState) -> dict:
        """处理混合意图中的闲聊开场（learn_then_casual 策略）"""
        question = state["question"]
        secondary_intents = state.get("secondary_intents", [])
        
        # 快速生成对闲聊部分的友好回应
        if "casual" in secondary_intents:
            casual_prompt = f"""用户说：{question}
            
请用 1-2 句话快速回应用户的闲聊部分，然后自然地转向学习问题。
要求：友好、简洁、自然过渡。"""
            
            response = self.llm.invoke(casual_prompt)
            casual_response = response.content
            
            return {
                "messages": [f"✓ 闲聊回应：{casual_response[:50]}..."]
            }
        
        return {
            "messages": [f"✓ 无需处理闲聊开场"]
        }



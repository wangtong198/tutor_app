"""分析子图的节点实现 - 通用设计，可独立测试"""
from langchain_core.messages import SystemMessage, HumanMessage
from pydantic import BaseModel, Field
from .analysis_state import AnalysisState
import os

class ValidityCheckResult(BaseModel):
    """合法性检查结果"""
    is_valid: bool = Field(description="输入是否合法合规")
    violation_reason: str = Field(description="违规原因", default="")


class IntentAnalysis(BaseModel):
    """意图分析结果 - 支持混合意图"""
    intent: str = Field(
        enum=["learning", "casual", "other"],
        description="主意图"
    )
    intent_confidence: float = Field(
        description="主意图置信度 0.0-1.0",
        default=0.9
    )
    secondary_intents: list[str] = Field(
        description="辅意图列表",
        default=[]
    )
    is_mixed: bool = Field(
        description="是否混合意图",
        default=False
    )
    handling_strategy: str = Field(
        enum=["direct_learning", "learn_then_casual", "casual_wrapper"],
        description="处理策略",
        default="direct_learning"
    )


class ComplexityAssessment(BaseModel):
    """复杂度评估结果"""
    complexity: str = Field(
        enum=["simple", "moderate", "complex"],
        description="复杂度级别"
    )
    complexity_confidence: float = Field(
        description="置信度 0.0-1.0",
        default=0.9
    )
    needs_todo_list: bool = Field(
        description="是否需要 TODO List",
        default=False
    )
    estimated_steps: int = Field(
        description="预估步骤数",
        default=1
    )
    reasoning: str = Field(
        description="判断理由",
        default=""
    )


class AnalysisNodes:
    """分析子图的节点 - 通用、可复用"""
    
    def __init__(self, llm):
        """
        初始化分析节点
        
        Args:
            llm: LLM 实例（支持 with_structured_output）
        """
        self.llm = llm
    
    # ==================== 第一步：合法性检查 ====================
    
    def validate_input(self, state: AnalysisState) -> dict:
        """
        合法性检查节点
        
        功能：
        1. 基本规则检查（长度、编码等）
        2. 敏感词检测
        3. 格式有效性
        """
        print(f"~~~~ state: {state}")
        input_text = state["input_text"]
        
        # 规则检查（0 cost）
        if not input_text or not input_text.strip():
            return {
                "is_valid": False,
                "violation_reason": "输入为空",
                "analysis_messages": ["✗ 规则检查：输入为空"]
            }
        
        max_prompt_len = os.getenv("MAX_PROMPT_LEN", 10000)
        if len(input_text) > max_prompt_len:
            return {
                "is_valid": False,
                "violation_reason": f"输入过长（>{max_prompt_len}字符）",
                "analysis_messages": ["✗ 规则检查：输入过长"]
            }
        
        # 敏感词检查（规则）
        banned_keywords = os.getenv("BANNED_KEYWORDS", "暴力,色情,毒品,赌博").split(",")
        for keyword in banned_keywords:
            if keyword in input_text:
                return {
                    "is_valid": False,
                    "violation_reason": f"包含不适当内容：{keyword}",
                    "analysis_messages": ["✗ 敏感词检查：包含违禁词"]
                }
        
        # 基础检查通过
        return {
            "is_valid": True,
            "violation_reason": "",
            "analysis_messages": ["✓ 基础有效性检查通过"]
        }
    
    # ==================== 第二步：意图检测 ====================
    
    def detect_intent(self, state: AnalysisState) -> dict:
        """
        意图检测节点
        
        功能：
        1. 判断用户意图（学习/闲聊/其他）
        2. 评估置信度
        """
        if not state["is_valid"]:
            # 如果已经不合法，跳过
            return {
                "intent": "other",
                "intent_confidence": 0.0,
                "analysis_messages": ["⊘ 跳过意图检测（输入无效）"]
            }
        
        input_text = state["input_text"]
        
        system_message = SystemMessage(
            content="""你是一个意图识别专家。分析用户输入的主意图和辅意图。

【分类标准】
- "learning"：与学习、做题、知识点讲解、作业、考试相关
- "casual"：闲聊、问候、世俗话题（天气、娱乐、玩乐等）
- "other"：无法明确判断

【混合意图处理】

当用户输入包含多个意图时：

1️⃣ 识别主意图（优先级：learning > casual > other）
2️⃣ 识别所有辅意图（列表形式）
3️⃣ 选择处理策略：

   【direct_learning】
   主意图 = learning，无明显辅意图
   处理：直接进行学习讲解
   例："这道题怎么做？"

   【learn_then_casual】
   主意图 = learning，有 casual 辅意图
   处理：先回应闲聊，再讲解学习
   例："天气真好，我有道题不会"

   【casual_wrapper】
   主意图 = casual，有弱 learning 辅意图
   处理：以闲聊为主，简单回答学习问题
   例："你好，顺便问1+1等于几"

【输出要求】
1. intent：主意图（learning/casual/other）
2. intent_confidence：主意图置信度（0.0-1.0）
3. secondary_intents：辅意图列表（可为空）
4. is_mixed：是否混合意图
5. handling_strategy：处理策略

【置信度指南】
- 0.9-1.0：意图明确
- 0.7-0.9：意图较明确
- 0.5-0.7：意图模糊，需要澄清
- <0.5：无法判断"""
        )
        user_message = HumanMessage(content=f"用户输入：{input_text}")
        messages = [system_message, user_message]
        
        response = self.llm.with_structured_output(IntentAnalysis).invoke(messages)
        
        # 生成分析日志
        analysis_log = [
            f"✓ 主意图：{response.intent}（置信度：{response.intent_confidence:.1%}）"
        ]
        
        if response.is_mixed:
            analysis_log.append(f"✓ 辅意图：{', '.join(response.secondary_intents) if response.secondary_intents else '无'}")
            analysis_log.append(f"✓ 策略：{response.handling_strategy}")
        
        return {
            "intent": response.intent,
            "intent_confidence": response.intent_confidence,
            "secondary_intents": response.secondary_intents,
            "is_mixed": response.is_mixed,
            "handling_strategy": response.handling_strategy,
            "analysis_messages": analysis_log
        }
    
    # ==================== 第三步：复杂度评估 ====================
    
    def assess_complexity(self, state: AnalysisState) -> dict:
        """
        复杂度评估节点
        
        功能：
        1. 评估问题复杂度（simple/moderate/complex）
        2. 判断是否需要 todo list
        3. 预估步骤数
        """
        if not state["is_valid"]:
            return {
                "complexity": "simple",
                "complexity_confidence": 0.0,
                "needs_todo_list": False,
                "estimated_steps": 1,
                "analysis_messages": ["⊘ 跳过复杂度评估（输入无效）"]
            }
        
        input_text = state["input_text"]
        intent = state.get("intent", "other")
        conversation_depth = state.get("conversation_depth", 1)
        
        # 构建上下文
        context = f"""
用户意图：{intent}
对话轮数：{conversation_depth}
"""
        
        system_message = SystemMessage(
            content="""你是一个任务复杂度评估专家。根据用户请求判断需要多少处理步骤。

【等级划分】

【Simple】一步完成
  特征：直接回答，无需信息检索
  流程：LLM 直接生成 → 返回答案
  例子："1+1等于几"、"你好"、"什么是云"
  步骤数：1
  
【Moderate】标准流程
  特征：需要查询知识库后再回答
  流程：LLM 理解 → 检索知识 → LLM 生成答案
  例子："讲解什么是分数"、"怎样学好数学"、"这道题怎么做"
  步骤数：2-3
  
【Complex】多步骤处理
  特征：需要分解为多个任务、分步骤执行、或需要规划
  流程：LLM 规划 → 分步执行 → 综合汇总
  例子："制定个月学习计划"、"找出我的学习弱点并改进"、"教我快速学会..."
  步骤数：3+

【判断关键点】
- 是否需要查询知识库？→ 需要则至少 Moderate
- 是否需要分步骤处理？→ 需要则至少 Moderate/Complex
- 是否需要规划和调整？→ 需要则 Complex
- 估计需要多少步？→ 对应复杂度

输出说明：
- complexity: simple/moderate/complex
- needs_todo_list: complex 才是 true
- estimated_steps: 预估步数（1 ~ 5+）
- complexity_confidence: 置信度

置信度 < 0.7 时系统会要求用户澄清。"""
        )
        user_message = HumanMessage(
            content=f"""用户输入：{input_text}

{context}

请评估复杂度。"""
        )
        messages = [system_message, user_message]
        
        response = self.llm.with_structured_output(ComplexityAssessment).invoke(messages)
        
        return {
            "complexity": response.complexity,
            "complexity_confidence": response.complexity_confidence,
            "needs_todo_list": response.needs_todo_list,
            "estimated_steps": response.estimated_steps,
            "analysis_messages": [
                f"✓ 复杂度评估：{response.complexity}"
                f"（置信度：{response.complexity_confidence:.1%}，预估步骤：{response.estimated_steps}）"
            ]
        }
    
    # ==================== 决策节点 ====================
    
    def check_needs_clarification(self, state: AnalysisState) -> dict:
        """
        检查是否需要澄清用户输入
        
        条件：
        1. 意图置信度 < 0.7
        2. 复杂度置信度 < 0.7
        """
        intent_conf = state.get("intent_confidence", 1.0)
        complexity_conf = state.get("complexity_confidence", 1.0)
        
        needs_clarification = (intent_conf < 0.7) or (complexity_conf < 0.7)
        
        if needs_clarification:
            messages = []
            if intent_conf < 0.7:
                messages.append(f"⚠️ 意图不清晰（置信度：{intent_conf:.1%}）")
            if complexity_conf < 0.7:
                messages.append(f"⚠️ 复杂度不确定（置信度：{complexity_conf:.1%}）")
            messages.append("→ 需要澄清用户输入")
        else:
            messages = ["✓ 分析完成，无需澄清"]
        
        return {
            "needs_clarification": needs_clarification,
            "analysis_messages": messages
        }


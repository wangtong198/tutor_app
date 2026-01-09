"""LangGraph State 定义"""
from typing import TypedDict, Annotated, Sequence
from operator import add


class TutorState(TypedDict):
    """主图的状态 - 用于学习辅导任务"""
    # 输入
    question: str                    # 学生提问的题目或问题
    student_id: str                  # 学生 ID
    conversation_depth: int          # 对话轮数
    
    # 来自分析子图的结果
    is_valid: bool                   # 输入是否合法合规
    violation_reason: str            # 违规原因（如果有）
    intent: str                      # 意图类型：learning/casual/other
    intent_confidence: float         # 意图置信度
    secondary_intents: list[str]     # 辅意图列表（混合意图）
    is_mixed: bool                   # 是否混合意图
    handling_strategy: str           # 处理策略
    complexity: str                  # 复杂度：simple/moderate/complex
    complexity_confidence: float     # 复杂度置信度
    needs_todo_list: bool            # 是否需要 TODO List
    estimated_steps: int             # 预估步骤数
    needs_clarification: bool        # 是否需要澄清
    previous_complexity: str         # 上一轮的复杂度
    
    # 中间过程（学习相关）
    question_type: str               # 题目类型：数学/语文/英语
    knowledge_points: list[str]      # 相关知识点
    retrieved_materials: list[dict]  # 检索到的教学素材
    
    # 输出
    explanation: str                 # 生成的讲解内容
    guiding_questions: list[str]     # 引导性问题
    
    # 元数据
    messages: Annotated[Sequence[str], add]  # 处理日志
    error: str | None                # 错误信息



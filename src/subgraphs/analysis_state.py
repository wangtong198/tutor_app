"""分析子图的 State 定义 - 与主图解耦"""
from typing import TypedDict, Annotated, Sequence
from operator import add


class AnalysisState(TypedDict):
    """分析子图的状态 - 仅包含分析相关的字段"""
    
    # 输入
    input_text: str                  # 用户输入文本（通用字段）
    
    # 第一步：合法性检查
    is_valid: bool                   # 输入是否合法合规
    violation_reason: str            # 违规原因（如果有）
    
    # 第二步：意图检测
    intent: str                      # 意图类型（学习/闲聊/其他）
    intent_confidence: float         # 意图置信度（0.0-1.0）
    secondary_intents: list[str]     # 辅意图列表（支持混合意图）
    is_mixed: bool                   # 是否是混合意图
    handling_strategy: str           # 处理策略（direct_learning/learn_then_casual/casual_wrapper）
    
    # 第三步：复杂度评估
    complexity: str                  # 复杂度：simple/moderate/complex
    complexity_confidence: float     # 复杂度置信度（0.0-1.0）
    needs_todo_list: bool            # 是否需要 todo List
    estimated_steps: int             # 预估步骤数
    
    # 上下文信息（支持追问场景）
    is_followup: bool                # 是否是追问
    conversation_depth: int          # 对话轮数
    previous_complexity: str         # 上一轮的复杂度
    
    # 元数据
    analysis_messages: Annotated[Sequence[str], add]  # 分析日志
    needs_clarification: bool        # 是否需要澄清


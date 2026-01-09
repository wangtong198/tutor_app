"""通用分析子图 - 与主图解耦的可复用组件"""
from langgraph.graph import StateGraph, START, END
from .analysis_state import AnalysisState
from .analysis_nodes import AnalysisNodes


def create_analysis_subgraph(llm):
    """
    创建通用的分析子图
    
    功能：
    1. 合法性检查（is_valid, violation_reason）
    2. 意图检测（intent, intent_confidence）
    3. 复杂度评估（complexity, complexity_confidence, needs_todo_list）
    4. 澄清判断（needs_clarification）
    
    Args:
        llm: LLM 实例
    
    Returns:
        CompiledGraph: 编译后的子图
    
    使用示例：
        ```python
        # 创建子图
        analysis_subgraph = create_analysis_subgraph(llm)
        
        # 在主图中使用
        builder.add_node("analyze", analysis_subgraph)
        builder.add_edge(START, "analyze")
        ```
    """
    
    # 初始化节点
    nodes = AnalysisNodes(llm)
    
    # 创建子图
    builder = StateGraph(AnalysisState)
    
    # ==================== 添加节点 ====================
    builder.add_node("validate", nodes.validate_input)           # 第一步：合法性检查
    builder.add_node("detect_intent", nodes.detect_intent)       # 第二步：意图检测
    builder.add_node("assess_complexity", nodes.assess_complexity)  # 第三步：复杂度评估
    builder.add_node("check_clarification", nodes.check_needs_clarification)  # 决策：是否需要澄清
    
    # ==================== 定义流程 ====================
    
    # 从 START 开始，先做合法性检查
    builder.add_edge(START, "validate")
    
    # 合法性检查之后的路由
    def route_after_validation(state: AnalysisState) -> str:
        """如果合法，继续意图检测；否则结束"""
        if state["is_valid"]:
            return "detect_intent"
        else:
            # 不合法则跳过后续分析
            return "check_clarification"
    
    builder.add_conditional_edges(
        "validate",
        route_after_validation,
        {
            "detect_intent": "detect_intent",
            "check_clarification": "check_clarification"
        }
    )
    
    # 意图检测后进行复杂度评估
    builder.add_edge("detect_intent", "assess_complexity")
    
    # 复杂度评估后检查是否需要澄清
    builder.add_edge("assess_complexity", "check_clarification")
    
    # 澄清检查后结束子图
    builder.add_edge("check_clarification", END)
    
    # ==================== 编译子图 ====================
    subgraph = builder.compile()
    
    return subgraph


# 便捷函数：直接调用分析子图（用于测试）
def analyze_input(input_text: str, llm, conversation_depth: int = 1):
    """
    便捷函数：直接分析用户输入
    
    Args:
        input_text: 用户输入
        llm: LLM 实例
        conversation_depth: 对话轮数（用于追问判断）
    
    Returns:
        dict: 分析结果
    """
    subgraph = create_analysis_subgraph(llm)
    
    result = subgraph.invoke({
        "input_text": input_text,
        "is_valid": False,
        "violation_reason": "",
        "intent": "other",
        "intent_confidence": 0.0,
        "complexity": "simple",
        "complexity_confidence": 0.0,
        "needs_todo_list": False,
        "estimated_steps": 1,
        "is_followup": False,
        "conversation_depth": conversation_depth,
        "previous_complexity": "",
        "analysis_messages": [],
        "needs_clarification": False,
    })
    
    return result


"""LangGraph 主图 - 学习辅导工作流"""
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.sqlite import SqliteSaver
from .state import TutorState
from .nodes import TutorNodes
from .subgraphs import create_analysis_subgraph
from .config import Config


def create_tutor_graph(llm, vectorstore, checkpointer):
    """创建学习辅导 Agent 的主图"""
    
    # ==================== 初始化 ====================
    # 初始化业务节点
    nodes = TutorNodes(llm, vectorstore)
    
    # 创建主图
    builder = StateGraph(TutorState)
    
    # ==================== 字段映射适配器 ====================
    def map_to_analysis_state(state: TutorState) -> dict:
        """将主图的 State 映射到分析子图的 State"""
        return {
            "input_text": state["question"],  # 主图用 question，子图用 input_text
            "is_valid": state.get("is_valid", False),
            "violation_reason": state.get("violation_reason", ""),
            "intent": state.get("intent", ""),
            "intent_confidence": state.get("intent_confidence", 0.0),
            "secondary_intents": state.get("secondary_intents", []),
            "is_mixed": state.get("is_mixed", False),
            "handling_strategy": state.get("handling_strategy", "direct_learning"),
            "complexity": state.get("complexity", ""),
            "complexity_confidence": state.get("complexity_confidence", 0.0),
            "needs_todo_list": state.get("needs_todo_list", False),
            "estimated_steps": state.get("estimated_steps", 1),
            "is_followup": state.get("is_followup", False),
            "conversation_depth": state.get("conversation_depth", 1),
            "previous_complexity": state.get("previous_complexity", ""),
            "analysis_messages": state.get("analysis_messages", []),
            "needs_clarification": state.get("needs_clarification", False),
        }
    
    def map_from_analysis_state(original_state: TutorState, analysis_state: dict) -> TutorState:
        """将分析子图的结果映射回主图的 State"""
        # 更新主图状态中的分析结果
        original_state["is_valid"] = analysis_state.get("is_valid", False)
        original_state["violation_reason"] = analysis_state.get("violation_reason", "")
        original_state["intent"] = analysis_state.get("intent", "")
        original_state["intent_confidence"] = analysis_state.get("intent_confidence", 0.0)
        original_state["secondary_intents"] = analysis_state.get("secondary_intents", [])
        original_state["is_mixed"] = analysis_state.get("is_mixed", False)
        original_state["handling_strategy"] = analysis_state.get("handling_strategy", "direct_learning")
        original_state["complexity"] = analysis_state.get("complexity", "")
        original_state["complexity_confidence"] = analysis_state.get("complexity_confidence", 0.0)
        original_state["needs_todo_list"] = analysis_state.get("needs_todo_list", False)
        original_state["estimated_steps"] = analysis_state.get("estimated_steps", 1)
        original_state["needs_clarification"] = analysis_state.get("needs_clarification", False)
        original_state["analysis_messages"] = analysis_state.get("analysis_messages", [])
        
        return original_state
    
    def analyze_with_adapter(state: TutorState) -> TutorState:
        """适配器节点：处理字段映射和子图调用"""
        # 映射到子图状态
        subgraph_state = map_to_analysis_state(state)
        
        # 调用子图
        analysis_subgraph = create_analysis_subgraph(llm)
        result = analysis_subgraph.invoke(subgraph_state)
        
        # 映射回主图状态
        return map_from_analysis_state(state, result)
    
    # ==================== 添加分析子图 ====================
    # 使用适配器节点代替直接子图
    builder.add_node("analyze", analyze_with_adapter)
    
    # ==================== 添加业务节点 ====================
    builder.add_node("classify", nodes.classify_question)
    builder.add_node("retrieve", nodes.retrieve_knowledge)
    builder.add_node("generate", nodes.generate_explanation)
    builder.add_node("validate", nodes.validate_output)
    builder.add_node("chat_casual", nodes.chat_casual)
    builder.add_node("handle_casual", nodes.handle_casual_opening)  # 混合意图：处理闲聊开场
    
    # ==================== 定义流程 ====================
    
    # 入口：START → 分析子图
    builder.add_edge(START, "analyze")
    
    # 分析子图后的路由逻辑
    def route_after_analysis(state: TutorState) -> str:
        """根据分析结果和混合意图处理"""
        
        # 1. 检查合法性
        if not state.get("is_valid", False):
            return END
        
        # 2. 检查是否需要澄清
        if state.get("needs_clarification", False):
            return END
        
        # 3. 根据处理策略路由（支持混合意图）
        strategy = state.get("handling_strategy", "direct_learning")
        intent = state.get("intent", "other")
        complexity = state.get("complexity", "simple")
        
        # 根据策略路由
        if strategy == "direct_learning":
            # 直接学习流程
            if complexity == "simple":
                return "generate"
            else:
                return "classify"
        
        elif strategy == "learn_then_casual":
            # 先处理闲聊，再学习
            # 注：可以在此添加 handle_casual 节点处理闲聊
            # 目前直接进入学习流程
            if complexity == "simple":
                return "generate"
            else:
                return "classify"
        
        elif strategy == "casual_wrapper":
            # 闲聊为主
            return "chat_casual"
        
        # 后备逻辑
        if intent == "casual":
            return "chat_casual"
        elif intent == "learning":
            if complexity == "simple":
                return "generate"
            else:
                return "classify"
        else:
            return "generate"
    
    builder.add_conditional_edges(
        "analyze",
        route_after_analysis,
        {
            "chat_casual": "chat_casual",
            "classify": "classify",
            "generate": "generate",
            END: END
        }
    )
    
    # ==================== 学习路径：分类 → 检索 → 生成 → 验证 ====================
    builder.add_edge("classify", "retrieve")
    builder.add_edge("retrieve", "generate")
    builder.add_edge("generate", "validate")
    
    # 验证后的路由
    def check_validation(state: TutorState) -> str:
        """检查生成内容质量"""
        # 只有学习相关的内容才需要质量检查
        if state.get("intent") != "learning":
            return END
        
        if state.get("error"):
            messages = state.get("messages", [])
            retry_count = sum(1 for msg in messages if "质量检查未通过" in msg)
            if retry_count < 2:  # 最多重试 1 次
                return "generate"
        return END
    
    builder.add_conditional_edges(
        "validate",
        check_validation,
        {
            "generate": "generate",
            END: END
        }
    )
    
    # ==================== 闲聊路径：直接结束 ====================
    builder.add_edge("chat_casual", END)
    
    # ==================== 直接生成路径：生成 → 结束 ====================
    # 当 generate 是直接从 analyze 来的时候，不进行验证
    # 这里通过单独的路由已经处理了
    
    # ==================== 编译 ====================
    graph = builder.compile(checkpointer=checkpointer)
    
    return graph

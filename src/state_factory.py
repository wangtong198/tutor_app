"""State 工厂 - 用于创建初始化的 State"""
from .state import TutorState


def create_initial_tutor_state(
    question: str,
    student_id: str,
    conversation_depth: int = 1,
    previous_complexity: str = ""
) -> TutorState:
    """
    创建初始化的 TutorState
    
    Args:
        question: 学生提问
        student_id: 学生 ID
        conversation_depth: 对话轮数（第一次为 1）
        previous_complexity: 上一轮的复杂度
    
    Returns:
        完整初始化的 TutorState
    """
    return {
        # 输入
        "question": question,
        "student_id": student_id,
        "conversation_depth": conversation_depth,
        
        # 来自分析子图的字段（初始值）
        "is_valid": False,
        "violation_reason": "",
        "intent": "",
        "intent_confidence": 0.0,
        "secondary_intents": [],
        "is_mixed": False,
        "handling_strategy": "direct_learning",
        "complexity": "",
        "complexity_confidence": 0.0,
        "needs_todo_list": False,
        "estimated_steps": 1,
        "needs_clarification": False,
        "previous_complexity": previous_complexity,
        
        # 业务字段（初始值）
        "question_type": "",
        "knowledge_points": [],
        "retrieved_materials": [],
        
        # 输出字段（初始值）
        "explanation": "",
        "guiding_questions": [],
        
        # 元数据
        "messages": [],
        "error": None
    }


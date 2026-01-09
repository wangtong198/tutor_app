"""LangChain 工具集合（可选扩展）"""
from langchain_core.tools import tool
from typing import Optional
import sqlite3
from .config import Config


@tool
def record_answer_history(student_id: str, question: str, is_correct: Optional[bool] = None) -> str:
    """记录学生答题历史
    
    Args:
        student_id: 学生 ID
        question: 题目内容
        is_correct: 是否答对（可选）
    
    Returns:
        记录结果
    """
    try:
        conn = sqlite3.connect(Config.SQLITE_DB_PATH)
        cursor = conn.cursor()
        
        # 创建表（如果不存在）
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS answer_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id TEXT NOT NULL,
                question TEXT NOT NULL,
                is_correct INTEGER,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # 插入记录
        cursor.execute("""
            INSERT INTO answer_history (student_id, question, is_correct)
            VALUES (?, ?, ?)
        """, (student_id, question, 1 if is_correct else 0 if is_correct is False else None))
        
        conn.commit()
        conn.close()
        
        return f"✓ 已记录学生 {student_id} 的答题历史"
    
    except Exception as e:
        return f"✗ 记录失败：{str(e)}"


@tool
def get_student_weak_points(student_id: str) -> str:
    """获取学生的薄弱知识点
    
    Args:
        student_id: 学生 ID
    
    Returns:
        薄弱知识点列表（JSON 格式）
    """
    try:
        conn = sqlite3.connect(Config.SQLITE_DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT question, COUNT(*) as error_count
            FROM answer_history
            WHERE student_id = ? AND is_correct = 0
            GROUP BY question
            ORDER BY error_count DESC
            LIMIT 5
        """, (student_id,))
        
        results = cursor.fetchall()
        conn.close()
        
        if not results:
            return "该学生暂无答题记录"
        
        weak_points = "\n".join([f"- {q} (错误 {c} 次)" for q, c in results])
        return f"学生 {student_id} 的薄弱点：\n{weak_points}"
    
    except Exception as e:
        return f"✗ 查询失败：{str(e)}"


@tool
def simple_calculator(expression: str) -> str:
    """简单计算器（用于数学题验证，不会直接告诉学生）
    
    Args:
        expression: 数学表达式（如 "5 - 2"）
    
    Returns:
        计算结果
    """
    try:
        # 安全计算（仅支持基本运算）
        allowed_chars = set("0123456789+-*/().")
        if not all(c in allowed_chars or c.isspace() for c in expression):
            return "不支持的表达式"
        
        result = eval(expression, {"__builtins__": {}}, {})
        return str(result)
    
    except Exception as e:
        return f"计算错误：{str(e)}"


# 工具列表（用于 Agent）
AVAILABLE_TOOLS = [
    record_answer_history,
    get_student_weak_points,
    simple_calculator
]



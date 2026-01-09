# 分析子图使用指南

## 📋 概述

分析子图（Analysis Subgraph）是一个**通用、解耦的组件**，负责对用户输入进行三层分析：

1. **合法性检查**（Validity Check）
2. **意图检测**（Intent Detection）
3. **复杂度评估**（Complexity Assessment）

## 🏗️ 架构设计

### 设计原则

- ✅ **完全解耦**：子图内部逻辑与主图无关
- ✅ **可复用**：可用于任何需要输入分析的 AI 应用
- ✅ **可独立测试**：无需依赖主图即可验证
- ✅ **清晰职责**：只负责"理解"，不负责"执行"

### 目录结构

```
src/subgraphs/
├── __init__.py                 # 子图模块的公共接口
├── analysis_state.py          # AnalysisState 定义
├── analysis_nodes.py          # 分析节点的具体实现
└── analysis_subgraph.py       # 子图的编译和暴露接口
```

## 🔄 三层分析流程

### 第一步：合法性检查（Validate）

```
检查内容：
├─ 基础有效性（非空、长度）
├─ 敏感词过滤
└─ 格式有效性

输出：
├─ is_valid: bool
└─ violation_reason: str
```

**例子：**
```
输入：""（空字符串）
输出：is_valid=False, violation_reason="输入为空"
```

### 第二步：意图检测（Detect Intent）

```
分类：
├─ "learning"  ← 学习相关（做题、讲解、知识点等）
├─ "casual"    ← 闲聊（问候、无关话题等）
└─ "other"     ← 其他无法判断

输出：
├─ intent: str
├─ intent_confidence: float (0.0-1.0)
└─ 置信度 > 0.7 时认为可信
```

**例子：**
```
输入："小明有 5 个苹果"
输出：intent="learning", confidence=0.95

输入："嗨，你好吗？"
输出：intent="casual", confidence=0.9

输入："什么？"
输出：intent="other", confidence=0.5  ← 不清晰，需要澄清
```

### 第三步：复杂度评估（Assess Complexity）

```
三级复杂度：

【Simple】
 能够直接回答，无需中间过程
 例："1+1等于几"、"你好"
 处理：轻量 LLM 或规则
 
【Moderate】
 需要一次检索 + 一次 LLM 调用
 例："讲解这道数学题"、"什么是分数"
 处理：完整 RAG 流程
 
【Complex】
 需要多轮推理、分步骤执行
 例："制定我的月学习计划"
 处理：生成 TODO List → 分步执行

输出：
├─ complexity: str
├─ complexity_confidence: float
├─ needs_todo_list: bool
└─ estimated_steps: int
```

## 🎯 集成到主图

### 基础集成

```python
# src/graph.py

from .subgraphs import create_analysis_subgraph

def create_tutor_graph(llm, vectorstore, checkpointer):
    builder = StateGraph(TutorState)
    
    # 1. 创建分析子图
    analysis_subgraph = create_analysis_subgraph(llm)
    builder.add_node("analyze", analysis_subgraph)
    
    # 2. 设置入口
    builder.add_edge(START, "analyze")
    
    # 3. 根据分析结果路由
    def route_after_analysis(state: TutorState) -> str:
        if not state["is_valid"]:
            return END  # 不合法，结束
        
        if state["needs_clarification"]:
            return END  # 需要澄清，返回提示
        
        # 根据复杂度和意图路由
        complexity = state["complexity"]
        intent = state["intent"]
        
        if intent == "casual":
            return "chat_casual"
        elif intent == "learning" and complexity == "simple":
            return "generate"
        elif intent == "learning" and complexity in ["moderate", "complex"]:
            return "classify"
        
        return "generate"
    
    builder.add_conditional_edges("analyze", route_after_analysis, {...})
    
    return builder.compile(checkpointer=checkpointer)
```

## 📊 State 字段说明

### 从分析子图获得的字段

```python
class TutorState(TypedDict):
    # 来自分析子图
    is_valid: bool                   # 输入是否合法
    violation_reason: str            # 违规原因
    intent: str                      # 意图：learning/casual/other
    intent_confidence: float         # 意图置信度 0.0-1.0
    complexity: str                  # 复杂度：simple/moderate/complex
    complexity_confidence: float     # 复杂度置信度 0.0-1.0
    needs_todo_list: bool            # 是否需要 TODO List
    estimated_steps: int             # 预估步骤数
    needs_clarification: bool        # 是否需要用户澄清
    previous_complexity: str         # 上一轮的复杂度（用于追问检测）
```

## 🧪 测试和调试

### 直接调用子图

```python
from src.subgraphs import analyze_input
from src.config import init_llm

llm = init_llm()

# 测试
result = analyze_input("讲解一下什么是分数", llm)

print(result["is_valid"])           # True
print(result["intent"])              # "learning"
print(result["intent_confidence"])   # 0.95
print(result["complexity"])          # "moderate"
print(result["needs_clarification"]) # False
```

### 在主应用中调试

启动应用后，每次交互会打印分析日志：

```
✓ 基础有效性检查通过
✓ 意图检测：learning（置信度：95%）
✓ 复杂度评估：moderate（置信度：90%，预估步骤：1）
✓ 分析完成，无需澄清
```

如果有问题：

```
✗ 规则检查：输入过长
⊘ 跳过意图检测（输入无效）

或

⚠️ 意图不清晰（置信度：55%）
⚠️ 复杂度不确定（置信度：60%）
→ 需要澄清用户输入
```

## 🔌 扩展子图

### 添加新的分析维度

如果需要添加新的分析（例如：情绪检测、主题识别），只需：

1. 在 `analysis_state.py` 中添加新字段
2. 在 `analysis_nodes.py` 中实现新节点
3. 在 `analysis_subgraph.py` 中集成到流程

**无需修改主图！**

### 示例：添加情绪检测

```python
# analysis_state.py
class AnalysisState(TypedDict):
    # ... 现有字段 ...
    sentiment: str                   # 情绪：positive/neutral/negative
    sentiment_confidence: float      # 情绪置信度

# analysis_nodes.py
def detect_sentiment(self, state: AnalysisState) -> dict:
    # 实现情绪检测逻辑
    ...

# analysis_subgraph.py
def create_analysis_subgraph(llm):
    # ... 添加节点 ...
    builder.add_node("detect_sentiment", nodes.detect_sentiment)
    
    # 在适当位置添加到流程中
    builder.add_edge("assess_complexity", "detect_sentiment")
    builder.add_edge("detect_sentiment", "check_clarification")
```

## 📈 性能优化

### 缓存分析结果

对于相同或相似的输入，可以缓存分析结果：

```python
from functools import lru_cache

@lru_cache(maxsize=100)
def cached_analysis(input_text: str):
    # 缓存分析结果
    return analyze_input(input_text, llm)
```

### 置信度阈值调整

如果系统过于严格（太多澄清请求），可以调整置信度阈值：

```python
# analysis_nodes.py
def check_needs_clarification(self, state: AnalysisState) -> dict:
    # 修改阈值
    CONFIDENCE_THRESHOLD = 0.6  # 从 0.7 改为 0.6
    
    needs_clarification = (
        state.get("intent_confidence", 1.0) < CONFIDENCE_THRESHOLD or
        state.get("complexity_confidence", 1.0) < CONFIDENCE_THRESHOLD
    )
```

## 📝 最佳实践

1. **优先相信规则检查**：合法性检查应该基于规则，LLM 只用于微调
2. **置信度很重要**：不要只看分类结果，也要看置信度
3. **支持多轮对话**：记录 `previous_complexity` 用于检测用户是否升级需求
4. **监控分析性能**：追踪分析子图的延迟和准确度
5. **定期迭代 Prompt**：根据真实用户数据优化分析 Prompt

## 🚀 下一步计划

- [ ] 添加情绪检测维度
- [ ] 实现缓存优化
- [ ] 添加置信度校准
- [ ] 支持多语言分析
- [ ] 实现用户反馈回路优化分析准确度


# 分析子图快速参考卡

## 🎯 关键概念

### 分析子图是什么？
一个**独立的、可复用的 LangGraph 子图**，负责对用户输入进行三层分析：
1. 合法性检查
2. 意图检测  
3. 复杂度评估

### 为什么要单独提取？
- ✅ **解耦**：分析逻辑与业务逻辑分离
- ✅ **复用**：可用于任何需要输入分析的应用
- ✅ **可测试**：独立测试，无需依赖主图
- ✅ **效率**：减少 LLM 调用次数，降低成本

---

## 📍 文件位置

```
src/subgraphs/
├── analysis_state.py      ← State 定义
├── analysis_nodes.py      ← 节点实现（validate, detect_intent, assess_complexity）
└── analysis_subgraph.py   ← 子图编译
```

---

## 🔄 三层分析详解

### 第 1 层：合法性检查
```python
# 输入：输入文本
# 输出：is_valid (bool), violation_reason (str)

检查项：
✓ 非空
✓ 长度 < 10000
✓ 无敏感词
```

### 第 2 层：意图检测
```python
# 输入：经验证的有效输入
# 输出：intent (str), intent_confidence (float)

分类：
• "learning"  → 学习相关（做题、讲解等）
• "casual"    → 闲聊（问候、无关话题）
• "other"     → 无法判断

置信度：
> 0.7   → 可信
0.5-0.7 → 需要澄清
```

### 第 3 层：复杂度评估
```python
# 输入：意图确定的输入
# 输出：complexity (str), complexity_confidence (float), 
#      needs_todo_list (bool), estimated_steps (int)

分类：
【Simple】 → 无需工具，直接回答
【Moderate】→ 需要一次 RAG（检索 + LLM）
【Complex】 → 需要分步骤处理

用途：
- complexity      → 决定处理流程
- confidence      → 是否需要澄清
- needs_todo_list → 是否生成 TODO List
- estimated_steps → 预估耗时
```

---

## 🚀 如何使用

### 在主图中集成

```python
from .subgraphs import create_analysis_subgraph

# 创建子图
analysis_subgraph = create_analysis_subgraph(llm)

# 添加到主图
builder.add_node("analyze", analysis_subgraph)
builder.add_edge(START, "analyze")

# 根据分析结果路由
def route_after_analysis(state):
    if not state["is_valid"]:
        return END
    if state["needs_clarification"]:
        return END
    
    if state["intent"] == "casual":
        return "chat_casual"
    elif state["complexity"] == "simple":
        return "generate"
    else:
        return "classify"
```

### 直接调用（测试）

```python
from src.subgraphs import analyze_input
from src.config import init_llm

result = analyze_input("讲解什么是分数", init_llm())

# 结果包含：
# - is_valid: bool
# - intent: str
# - complexity: str
# - needs_clarification: bool
# - 等等
```

---

## 📊 关键 State 字段

来自分析子图的输出：

| 字段 | 类型 | 范围 | 说明 |
|------|------|------|------|
| `is_valid` | bool | - | 输入是否合法 |
| `intent` | str | learning/casual/other | 意图类型 |
| `intent_confidence` | float | 0.0-1.0 | 意图置信度 |
| `complexity` | str | simple/moderate/complex | 复杂度 |
| `complexity_confidence` | float | 0.0-1.0 | 复杂度置信度 |
| `needs_todo_list` | bool | - | 是否需要 TODO |
| `needs_clarification` | bool | - | 是否需要澄清 |

---

## 🎮 路由决策树

```
合法性检查
├─ 不合法 → END（提示违规）
└─ 合法
   └─ 意图检测
      ├─ 置信度 < 0.7 → 需要澄清 → END
      └─ 置信度 >= 0.7
         └─ 复杂度评估
            ├─ 置信度 < 0.7 → 需要澄清 → END
            └─ 置信度 >= 0.7
               ├─ casual → chat_casual
               ├─ learning + simple → generate
               └─ learning + moderate/complex → classify → ...
```

---

## ⚡ Token 效率

**旧方案（无子图）：**
```
detect_intent (LLM #1)  → 300 tokens
classify_question (LLM #2) → 200 tokens
─────────────────────────────
总计：~500 tokens
```

**新方案（合并分析）：**
```
分析子图（intent + complexity）→ 350 tokens（1 次 LLM）
classify_question（可选）       → 200 tokens
─────────────────────────────
总计：~350-550 tokens（节省 30%）
```

---

## 🧪 测试清单

- [ ] 简单闲聊："你好" → casual + simple
- [ ] 简单题目："1+1" → learning + simple  
- [ ] 中等题目："讲解分数" → learning + moderate
- [ ] 复杂任务："制定学习计划" → learning + complex
- [ ] 不合法输入：空字符串 → is_valid=False
- [ ] 不清晰输入："什么？" → needs_clarification=True
- [ ] 会话恢复：记录 previous_complexity

---

## 🔧 常见扩展

### 添加新分析维度

只需修改 3 个文件：

1. **analysis_state.py**
   ```python
   class AnalysisState(TypedDict):
       # ... 添加新字段 ...
       new_field: str
   ```

2. **analysis_nodes.py**
   ```python
   def detect_new_field(self, state):
       # 实现新分析逻辑
       pass
   ```

3. **analysis_subgraph.py**
   ```python
   builder.add_node("detect_new", nodes.detect_new_field)
   builder.add_edge(..., "detect_new")
   ```

**不需要修改主图！**

---

## 📚 相关文档

- `ANALYSIS_SUBGRAPH_GUIDE.md` - 详细使用指南
- `SUBGRAPH_INTEGRATION_SUMMARY.md` - 集成总结
- `src/subgraphs/analysis_nodes.py` - 代码注释

---

## 🎯 性能指标目标

| 指标 | 目标 |
|------|------|
| 平均分析时间 | < 2s |
| 意图准确率 | > 95% |
| 复杂度准确率 | > 90% |
| Token 节省 | 30%+ |

---

## ⚠️ 常见问题

**Q: 如果意图置信度很低怎么办？**
A: 设置 `needs_clarification=True`，返回给用户要求澄清。

**Q: 可以改变置信度阈值吗？**
A: 可以，在 `analysis_nodes.py` 的 `check_needs_clarification` 中修改。

**Q: 如何独立测试子图？**
A: 使用 `analyze_input()` 便捷函数，无需启动完整主图。

**Q: 子图会影响主图性能吗？**
A: 不会，子图实际上**降低**了成本（减少 LLM 调用）。

---

**Created: 2025-01-09**  
**Status: Ready for Testing** ✓


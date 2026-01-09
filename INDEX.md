# 📑 项目索引

快速查找你需要的文件和信息。

---

## 🚀 快速开始

| 你想做什么 | 查看这个文件 |
|-----------|------------|
| 📖 了解项目概况 | [README.md](README.md) |
| ⚡ 5 分钟启动系统 | [QUICK_START.md](QUICK_START.md) |
| 📋 查看完整方案 | [IMPLEMENTATION_PLAN.md](IMPLEMENTATION_PLAN.md) |
| 🏗️ 理解架构设计 | [ARCHITECTURE.md](ARCHITECTURE.md) |
| 📁 了解文件结构 | [PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md) |
| ✅ 查看交付清单 | [SUMMARY.md](SUMMARY.md) |

---

## 📂 核心代码文件

### 应用入口
- **[app.py](app.py)** - Gradio Web 应用主程序（启动这个文件）

### 核心逻辑（src/）
| 文件 | 功能 | 关键内容 |
|------|------|---------|
| [src/config.py](src/config.py) | 配置管理 | `init_llm()`, `init_embeddings()`, `init_vectorstore()` |
| [src/state.py](src/state.py) | State 定义 | `TutorState` TypedDict |
| [src/nodes.py](src/nodes.py) | Graph 节点 | `classify_question`, `retrieve_knowledge`, `generate_explanation`, `validate_output` |
| [src/graph.py](src/graph.py) | 工作流构建 | `create_tutor_graph()` |
| [src/instrumentation.py](src/instrumentation.py) | Phoenix 追踪 | `setup_phoenix_tracing()` |
| [src/tools.py](src/tools.py) | LangChain 工具 | `record_answer_history`, `get_student_weak_points`, `simple_calculator` |

### 工具脚本（scripts/）
| 文件 | 用途 | 命令 |
|------|------|------|
| [scripts/init_data.py](scripts/init_data.py) | 初始化向量库 | `python scripts/init_data.py` |
| [scripts/test_connection.py](scripts/test_connection.py) | 测试 LLM 连接 | `python scripts/test_connection.py` |
| [scripts/start_all.sh](scripts/start_all.sh) | 一键启动 | `./scripts/start_all.sh` |

---

## 📊 数据文件

### Mock 数据（mock_data/）
| 文件 | 内容 | 数量 |
|------|------|------|
| [mock_data/questions.json](mock_data/questions.json) | 题库数据 | 7 道题目 |
| [mock_data/knowledge_base.json](mock_data/knowledge_base.json) | 知识点讲解 | 6 个知识点 |
| [mock_data/safety_rules.json](mock_data/safety_rules.json) | 安全规则 | 黑名单 + 验证规则 |

---

## ⚙️ 配置文件

| 文件 | 用途 |
|------|------|
| [env.example](env.example) | 环境变量模板（复制为 .env） |
| [requirements.txt](requirements.txt) | Python 依赖列表 |
| [docker-compose.yml](docker-compose.yml) | Phoenix 服务配置 |

---

## 📚 文档分类

### 面向新手
1. [README.md](README.md) - 项目概述
2. [QUICK_START.md](QUICK_START.md) - 快速启动（5 分钟上手）

### 面向开发者
3. [PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md) - 文件结构说明
4. [ARCHITECTURE.md](ARCHITECTURE.md) - 架构设计理念

### 面向项目经理
5. [IMPLEMENTATION_PLAN.md](IMPLEMENTATION_PLAN.md) - 实施计划（3 个 Phase）
6. [SUMMARY.md](SUMMARY.md) - 交付总结

---

## 🔍 按场景查找

### 场景 1：我要启动系统
```bash
# 1. 查看快速启动指南
cat QUICK_START.md

# 2. 配置环境
cp env.example .env
vi .env

# 3. 安装依赖
pip install -r requirements.txt

# 4. 初始化数据
python scripts/init_data.py

# 5. 启动应用
python app.py
```

### 场景 2：我要修改 Prompt
📝 编辑文件：[src/nodes.py](src/nodes.py)  
📍 查找函数：`generate_explanation()`  
🔧 修改：`system_prompt` 变量

### 场景 3：我要添加新题目
📝 编辑文件：[mock_data/questions.json](mock_data/questions.json)  
📋 格式参考：
```json
{
  "id": "math_xxx",
  "subject": "数学",
  "grade": "三年级",
  "question": "题目内容",
  "answer": "答案",
  "knowledge_points": ["知识点1"],
  "difficulty": "简单"
}
```
🔄 重新初始化：`python scripts/init_data.py`

### 场景 4：我要切换 LLM
📝 编辑文件：[.env](.env)  
🔧 修改：
```bash
LOCAL_LLM_URL=http://your-llm-url/v1
LOCAL_LLM_MODEL=your-model-name
```
🧪 测试：`python scripts/test_connection.py`

### 场景 5：我要查看追踪数据
🌐 访问：http://localhost:6006  
📊 可查看：
- LLM 输入输出
- 向量检索结果
- 节点执行时间
- 错误堆栈

### 场景 6：我要添加新功能
📋 步骤：
1. 定义 State 字段：[src/state.py](src/state.py)
2. 实现节点逻辑：[src/nodes.py](src/nodes.py)
3. 修改工作流：[src/graph.py](src/graph.py)
4. 更新界面：[app.py](app.py)

---

## 🐛 故障排查

### 问题：LLM 连接失败
📝 检查文件：[.env](.env)  
🧪 运行测试：`python scripts/test_connection.py`  
📖 参考文档：[QUICK_START.md](QUICK_START.md) Q1

### 问题：向量库为空
🔄 重新初始化：`python scripts/init_data.py`  
📁 检查目录：`ls -lh chroma_db/`  
📖 参考文档：[QUICK_START.md](QUICK_START.md) Q2

### 问题：Phoenix 无法访问
🐳 检查容器：`docker compose ps`  
🔄 重启服务：`docker compose restart`  
📖 参考文档：[QUICK_START.md](QUICK_START.md) Q3

### 问题：回答质量不好
📝 调整 Prompt：[src/nodes.py](src/nodes.py) → `generate_explanation()`  
📊 查看追踪：http://localhost:6006  
📖 参考文档：[ARCHITECTURE.md](ARCHITECTURE.md) → Prompt 调优

---

## 📈 扩展路线

### Phase 1（已完成）✅
- [x] 基础辅导流程
- [x] 向量检索
- [x] 持久化会话
- [x] Phoenix 追踪

### Phase 2（待实现）
详见 [IMPLEMENTATION_PLAN.md](IMPLEMENTATION_PLAN.md) Phase 2 部分：
- [ ] OCR 集成
- [ ] HITL（人机协作）
- [ ] 学生档案系统

### Phase 3（待实现）
详见 [IMPLEMENTATION_PLAN.md](IMPLEMENTATION_PLAN.md) Phase 3 部分：
- [ ] Docker 部署
- [ ] 负载均衡
- [ ] 监控告警

---

## 📊 项目统计

```
总文件数：23
├── 核心代码：7 个 Python 文件
├── 工具脚本：4 个文件
├── Mock 数据：3 个 JSON 文件
├── 配置文件：3 个
└── 文档：6 个 Markdown 文件

代码行数：~1500 行
文档字数：~15000 字
```

---

## 🔗 外部资源

### 官方文档
- [LangGraph 文档](https://langchain-ai.github.io/langgraph/)
- [LangChain 文档](https://python.langchain.com/)
- [Chroma 文档](https://docs.trychroma.com/)
- [Arize Phoenix 文档](https://docs.arize.com/phoenix/)

### 推荐阅读
- [Durable Execution 概念](https://en.wikipedia.org/wiki/Durable_execution)
- [启发式教学法](https://zh.wikipedia.org/wiki/%E5%90%AF%E5%8F%91%E5%BC%8F%E6%95%99%E5%AD%A6)

---

## 📞 快速命令参考

```bash
# 环境准备
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt

# 配置
cp env.example .env

# 测试
python scripts/test_connection.py

# 初始化
python scripts/init_data.py

# 启动 Phoenix
docker compose up -d

# 启动应用
python app.py

# 访问地址
# - 应用：http://localhost:7860
# - Phoenix：http://localhost:6006
```

---

**💡 提示：** 使用 `Ctrl+F` 在本文件中搜索关键词，快速定位你需要的内容。



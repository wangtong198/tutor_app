<<<<<<< HEAD
# tutor_app
=======
# 🎓 小学生学习辅导 AI 系统

基于 LangGraph + LangChain + Chroma 的本地部署 AI 辅导助手。

## ✨ 特性

- ✅ **本地部署**：所有组件可完全离线运行
- ✅ **启发式教学**：不直接给答案，引导学生思考
- ✅ **持久化会话**：支持中断恢复（Durable Execution）
- ✅ **可观测性**：Arize Phoenix 完整追踪
- ✅ **免费开源**：无需付费 API

## 🏗️ 架构

```
Interface (Gradio)
    ↓
LangGraph Workflow
    ↓
Memory (Chroma + SQLite)
    ↓
Local LLM + Embeddings
    ↓
Observability (Phoenix)
```

## 📋 前置要求

1. **Python 3.10+**
2. **本地 LLM 服务**（支持 OpenAI 兼容接口）
   - 推荐：Ollama, vLLM, LM Studio
3. **Docker**（用于运行 Phoenix）

## 🚀 快速开始

### 1. 安装依赖

```bash
# 克隆或进入项目目录
cd tutor-app

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt
```

### 2. 配置环境变量

```bash
# 复制配置模板
cp .env.example .env

# 编辑 .env 文件，配置你的本地 LLM 地址
# LOCAL_LLM_URL=http://localhost:8000/v1
# LOCAL_LLM_MODEL=qwen2.5
```

### 3. 启动 Phoenix（可观测性）

```bash
# 使用 Docker 启动
docker compose up -d

# 检查状态
docker compose ps

# 访问 http://localhost:6006
```

### 4. 初始化数据

```bash
# 加载 Mock 数据到向量库
python scripts/init_data.py

# 输出示例：
# ✅ 成功导入 13 条数据到向量库
```

### 5. 启动应用

```bash
# 运行 Gradio 应用
python app.py

# 访问 http://localhost:7860
```

## 📊 测试示例

在 Gradio 界面输入以下题目测试：

### 数学题
```
小明有 5 个苹果，吃了 2 个，还剩几个？
```

### 语文题
```
请解释词语：五彩缤纷
```

### 复杂题
```
一个班级有 40 个学生，其中 3/5 是女生，女生有多少人？
```

## 🔧 配置说明

### 本地 LLM 配置

**选项 1：使用 Ollama**
```bash
# 安装 Ollama
curl -fsSL https://ollama.com/install.sh | sh

# 拉取模型
ollama pull qwen2.5:7b

# Ollama 会自动启动服务在 http://localhost:11434
# 在 .env 中配置：
# LOCAL_LLM_URL=http://localhost:11434/v1
```

**选项 2：使用 vLLM**
```bash
# 启动 vLLM 服务
python -m vllm.entrypoints.openai.api_server \
    --model Qwen/Qwen2.5-7B-Instruct \
    --host 0.0.0.0 \
    --port 8000

# 在 .env 中配置：
# LOCAL_LLM_URL=http://localhost:8000/v1
```

### 嵌入模型

默认使用 `BAAI/bge-small-zh-v1.5`（约 100MB），首次运行会自动下载到本地。

## 📁 项目结构

```
tutor-app/
├── src/
│   ├── config.py           # 配置管理
│   ├── state.py            # LangGraph State 定义
│   ├── nodes.py            # Graph 节点实现
│   ├── graph.py            # Graph 构建
│   └── instrumentation.py  # Phoenix 追踪
├── scripts/
│   └── init_data.py        # 数据初始化脚本
├── mock_data/              # Mock 数据
│   ├── questions.json      # 题库
│   ├── knowledge_base.json # 知识点
│   └── safety_rules.json   # 安全规则
├── app.py                  # Gradio 主应用
├── requirements.txt
├── docker-compose.yml      # Phoenix 服务
└── README.md
```

## 🔍 可观测性

访问 Phoenix Dashboard (http://localhost:6006) 可查看：

- 每个会话的完整追踪
- LLM 调用详情（Prompt/Response）
- Token 使用统计
- 执行时间分析

## 🛡️ 安全机制

1. **输入过滤**：基于关键词黑名单
2. **输出验证**：正则检测是否直接给出答案
3. **质量检查**：自动重试不合格的回答

## 📝 下一步扩展

- [ ] 集成 PaddleOCR（拍照识别题目）
- [ ] 增加 HITL（家长审核）
- [ ] 学生档案系统（记录学习历史）
- [ ] 语音交互（Whisper）
- [ ] 知识点可视化

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📄 许可证

MIT License


>>>>>>> 0b37eeb (baseline)

#!/bin/bash

echo "🚀 启动小学生学习辅导 AI 系统"
echo "================================"

# 检查虚拟环境
if [ ! -d "venv" ]; then
    echo "❌ 未找到虚拟环境，请先运行：python -m venv venv"
    exit 1
fi

# 激活虚拟环境
source venv/bin/activate

# 检查是否已初始化数据
if [ ! -d "chroma_db" ]; then
    echo "📊 首次运行，正在初始化数据..."
    python scripts/init_data.py
    if [ $? -ne 0 ]; then
        echo "❌ 数据初始化失败"
        exit 1
    fi
fi

# 启动 Phoenix
echo ""
echo "🔍 尝试启动 Phoenix 追踪服务..."
# 检查 docker 是否可用且 daemon 是否运行
if command -v docker &> /dev/null && docker ps &> /dev/null; then
    docker compose up -d
    if [ $? -ne 0 ]; then
        echo "⚠️  Docker 启动 Phoenix 失败，程序将尝试在 Python 中启动本地实例"
    fi
else
    echo "ℹ️  未检测到 Docker 环境或 Daemon 未运行，Phoenix 将在应用启动时自动在 Python 中启动"
fi

# 等待 Phoenix 启动
sleep 2

# 启动主应用
echo ""
echo "🎓 启动 Gradio 应用..."
python app.py



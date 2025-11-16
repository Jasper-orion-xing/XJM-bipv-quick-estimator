#!/bin/bash
# 双击运行本项目（macOS）
cd "$(dirname "$0")"

# 如果没有虚拟环境就创建并安装依赖
if [ ! -d ".venv" ]; then
  /usr/bin/python3 -m venv .venv
  source .venv/bin/activate
  python -m pip install -U pip
  if [ -f requirements.txt ]; then
    # 使用预编译包避免 pyarrow 编译问题
    python -m pip install --only-binary :all: -r requirements.txt
  else
    python -m pip install --only-binary :all: streamlit matplotlib numpy
  fi
else
  source .venv/bin/activate
fi

# 启动
python -m streamlit run app.py
read -n 1 -s -r -p "按任意键关闭窗口..."

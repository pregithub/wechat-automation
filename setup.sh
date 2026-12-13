#!/bin/bash

echo "========================================"
echo "  企业微信 API 自动化 - 安装脚本"
echo "========================================"

# 检查 Python 版本
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "📌 Python 版本: $python_version"

# 创建虚拟环境（可选）
# python3 -m venv venv
# source venv/bin/activate

# 安装依赖
echo "📦 安装依赖包..."
pip3 install -r requirements.txt

echo ""
echo "========================================"
echo "  安装完成！"
echo "========================================"
echo ""
echo "下一步："
echo "1. 编辑 config/config.yaml 填入企业微信凭证"
echo "2. 运行 python3 src/wechat_bot.py 启动机器人"
echo ""
echo "获取企业微信凭证的方法："
echo "  1. 访问 https://work.weixin.qq.com/"
echo "  2. 登录企业微信（如没有需要注册）"
echo "  3. 进入「应用管理」→「自建应用」"
echo "  4. 创建应用后获取 AgentId 和 Secret"
echo "  5. 在「我的企业」中获取 CorpID"
echo ""

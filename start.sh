#!/bin/bash
cd "$(dirname "$0")/backend"
echo "🚀 启动桥梁病害整治方案生成器后端..."
echo "   前端: 用浏览器打开 ../frontend/index.html"
echo "   API文档: http://localhost:8000/docs"
python3 -m uvicorn main:app --reload --port 8000

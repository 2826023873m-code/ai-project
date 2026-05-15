基于 Flask + DeepSeek API 的 AI 聊天助手项目。

项目介绍

这是一个基于 Flask 开发的 AI 聊天助手，接入了 DeepSeek API，实现了类似 ChatGPT 的网页聊天功能。

项目支持：

AI 智能对话
前端聊天界面
用户 / AI 头像
聊天气泡 UI
API 调用
Flask 后端服务
静态资源管理

适合作为：

Python Flask 学习项目
AI 应用开发练手项目
GitHub 开源项目
校招简历项目
技术栈
后端
Python
Flask
Requests
前端
HTML
CSS
JavaScript
AI 接口
DeepSeek API
项目结构
AI-Chat-Assistant
│
├── static/               # 静态资源
│   ├── style.css
│   ├── script.js
│   ├── ai.png
│   └── user.png
│
├── templates/
│   └── index.html
│
├── uploads/
│
├── app.py                # Flask 主程序
├── requirements.txt      # 项目依赖
├── .gitignore
└── .env
安装教程
1. 克隆项目
git clone https://github.com/2826023873m-code/ai-project.git
2. 进入项目目录
cd ai-project
3. 创建虚拟环境
python -m venv venv
4. 激活虚拟环境
Windows
venv\Scripts\activate
Mac/Linux
source venv/bin/activate
安装依赖
pip install -r requirements.txt
配置 API Key

在项目根目录创建 .env 文件：

DEEPSEEK_API_KEY=你的API_KEY
启动项目
python app.py

然后打开浏览器：

http://127.0.0.1:5000
项目展示
images/ai-demo.png



后续优化方向
。。。

开源协议

MIT License

作者

GitHub:

https://github.com/2826023873m-code
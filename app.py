# -*- coding: utf-8 -*-

from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import requests
import os
import json
from dotenv import load_dotenv

# 加载 .env
load_dotenv()

app = Flask(__name__)
CORS(app)

# DeepSeek API Key
API_KEY = os.getenv("DEEPSEEK_API_KEY")


# 首页
@app.route("/")
def home():
    return render_template("index.html")


# 聊天接口
@app.route("/chat", methods=["POST"])
def chat():
    try:
        # 获取前端数据
        data = request.get_json()

        # 获取用户消息
        user_message = data.get("message", "")

        # 空消息检测
        if user_message.strip() == "":
            return jsonify({
                "reply": "请输入内容"
            })

        # DeepSeek API
        url = "https://api.deepseek.com/chat/completions"

        # 请求头
        headers = {
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json; charset=utf-8"
        }

        # 请求体
        payload = {
            "model": "deepseek-chat",
            "messages": [
                {
                    "role": "user",
                    "content": user_message
                }
            ],
            "temperature": 0.7
        }

        # 发送请求（彻底解决中文编码问题）
        response = requests.post(
            url,
            headers=headers,
            data=json.dumps(payload, ensure_ascii=False).encode("utf-8")
        )

        # 转 json
        result = response.json()

        # API 报错处理
        if "choices" not in result:
            return jsonify({
                "reply": f"API错误: {result}"
            })

        # AI 回复
        ai_reply = result["choices"][0]["message"]["content"]

        # 返回前端
        return jsonify({
            "reply": ai_reply
        })

    except Exception as e:
        return jsonify({
            "reply": f"发生错误: {str(e)}"
        })


# 启动项目
if __name__ == "__main__":
    import os

    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000))
    )
# -*- coding: utf-8 -*-
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from fastapi import UploadFile, File
from pypdf import PdfReader
from dotenv import load_dotenv
import requests
import os

# 加载环境变量
load_dotenv()

# 创建 FastAPI 实例
app = FastAPI()

# 模板目录
templates = Jinja2Templates(directory="templates")

# 静态文件目录
app.mount(
    "/static",
    StaticFiles(directory="static"),
    name="static"
)

# 允许跨域
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# DeepSeek API Key
API_KEY = os.getenv("DEEPSEEK_API_KEY")
# 存储 PDF 文本
pdf_content = ""
vector_db = None


# 请求数据模型
class ChatRequest(BaseModel):
    message: str


# 首页
@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html"
    )
# 读取 PDF 文本
def read_pdf(file_path):
    text = ""

    reader = PdfReader(file_path)

    for page in reader.pages:
        content = page.extract_text()

        if content:
            text += content + "\n"

    return text
# 聊天接口
@app.post("/chat")
def chat(data: ChatRequest):
    try:
        # 获取用户消息
        user_message = data.message

        # 空消息检测
        if user_message.strip() == "":
            return {
                "reply": "请输入内容"
            }

        # DeepSeek API
        url = "https://api.deepseek.com/chat/completions"

        # 请求头
        headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

        
        # 相似内容检索
        context = ""

        if vector_db:
            docs = vector_db.similarity_search(
         user_message,
         k=3
        )

            context = "\n".join(
        [doc.page_content for doc in docs]
        )
        # 请求体
        payload = {
            "model": "deepseek-chat",
            "messages": [
    {
    "role": "system",
    "content": f"""
你是一个文档问答助手。

请优先根据下面内容回答：

{context}

如果没有相关内容，
再使用你的知识回答。
"""
},
    {
        "role": "user",
        "content": user_message
    }
],
            "temperature": 0.7
        }

        # 请求 API
        response = requests.post(
    url,
    headers=headers,
    json=payload
)

        result = response.json()

        # API 报错
        if "choices" not in result:
            return {
                "reply": f"API错误: {result}"
            }

        # AI 回复
        ai_reply = result["choices"][0]["message"]["content"]

        return {
            "reply": ai_reply
        }

    except Exception as e:
        return {
            "reply": f"发生错误: {str(e)}"
        }
    # PDF 上传接口
@app.post("/upload")
async def upload_pdf(
    file: UploadFile = File(...)
):
    try:
        global pdf_content
        global vector_db

        # 只允许 PDF
        if not file.filename.endswith(".pdf"):
            return {
                "message": "只能上传 PDF 文件"
            }

        # 保存路径
        save_path = os.path.join(
            "uploads",
            file.filename
        )

        # 保存文件
        with open(save_path, "wb") as f:
            f.write(await file.read())

        # 读取 PDF 内容
        pdf_text = read_pdf(save_path)

        pdf_content = pdf_text

        # 文本分块
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=50
        )

        texts = text_splitter.split_text(
            pdf_text
        )

        # 向量模型
        embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )

        # 创建向量数据库
        vector_db = FAISS.from_texts(
            texts,
            embeddings
        )

        return {
            "message": "上传成功",
            "filename": file.filename,
            "preview": pdf_text[:1000]
        }

    except Exception as e:
        return {
            "message": f"上传失败: {str(e)}"
        }
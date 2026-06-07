import os
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

load_dotenv()

app = FastAPI(
    title="桥梁病害整治方案生成器 API",
    description="教学 Demo — 展示前后端接口交互全流程",
    version="1.0.0"
)

# 允许所有来源（本地教学 demo，file:// 打开前端也能访问）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

from routers.generate import router
app.include_router(router)


@app.get("/")
def root():
    return {"message": "桥梁病害整治方案生成器 API 运行中", "docs": "/docs"}

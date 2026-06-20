"""
家谱管理系统 - FastAPI入口
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import init_db
from app.routers import families, members, canvas, books, history

@asynccontextmanager
async def lifespan(app: FastAPI):
    print(f"[家谱] {settings.APP_NAME} 启动...")
    print(f"[家谱] 环境: {settings.APP_ENV}")
    print(f"[家谱] 版本: {settings.APP_VERSION}")
    await init_db()
    print(f"[家谱] 数据库初始化完成")
    yield
    print(f"[家谱] {settings.APP_NAME} 关闭...")


app = FastAPI(
    title="家谱管理系统 API",
    description="""
功能模块:

家族管理 /families - 创建家族、家族列表、邀请成员

成员管理 /members - 添加成员、编辑信息、关系管理

画布树图 /canvas - 无限代树图、可视化浏览、导出JSON

图书阅读 /books - 上传家谱图书、PDF/图片阅读、OCR识别

历史版本 /history - 创建快照、版本管理、恢复历史

技术栈: FastAPI + SQLAlchemy + MySQL + Redis
""",
    version=settings.APP_VERSION,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", summary="健康检查")
async def health_check():
    return {"status": "healthy", "name": settings.APP_NAME, "version": settings.APP_VERSION}


@app.get("/", summary="根路径")
async def root():
    return {"name": settings.APP_NAME, "version": settings.APP_VERSION, "docs": "/docs"}


app.include_router(families.router, prefix="/families", tags=["家族管理"])
app.include_router(members.router, prefix="/members", tags=["成员管理"])
app.include_router(canvas.router, prefix="/canvas", tags=["画布树图"])
app.include_router(books.router, prefix="/books", tags=["图书阅读"])
app.include_router(history.router, prefix="/history", tags=["历史版本"])

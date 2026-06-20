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
    """应用生命周期管理"""
    print(f"[家谱] {settings.APP_NAME} 启动...")
    print(f"[家谱] 环境: {settings.APP_ENV}")
    print(f"[家谱] 版本: {settings.APP_VERSION}")
    await init_db()
    print(f"[家谱] 数据库初始化完成")
    yield
    print(f"[家谱] {settings.APP_NAME} 关闭...")


app = FastAPI(
    title=settings.APP_NAME,
    description="家谱管理系统后端API - 多用户多家族家谱管理、画布树图、图书阅读器",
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


@app.get("/health")
async def health_check():
    return {"status": "healthy", "name": settings.APP_NAME, "version": settings.APP_VERSION}


@app.get("/")
async def root():
    return {"name": settings.APP_NAME, "version": settings.APP_VERSION, "docs": "/docs"}


# 注册路由
app.include_router(families.router, prefix="/families", tags=["家族管理"])
app.include_router(members.router, prefix="/members", tags=["成员管理"])
app.include_router(canvas.router, prefix="/canvas", tags=["画布树图"])
app.include_router(books.router, prefix="/books", tags=["图书阅读"])
app.include_router(history.router, prefix="/history", tags=["历史版本"])

"""
家谱管理系统 - FastAPI入口
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    print(f"[家谱] {settings.APP_NAME} 启动...")
    print(f"[家谱] 环境: {settings.APP_ENV}")
    print(f"[家谱] 版本: {settings.APP_VERSION}")
    # 初始化数据库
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

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# 健康检查
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "env": settings.APP_ENV,
    }


# 根路径
@app.get("/")
async def root():
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
        "docs": "/docs",
    }


# 注册路由（待实现）
# from app.routers import auth, users, families, members, relations, canvas, books, history, payments, matching
# app.include_router(auth.router, prefix="/auth", tags=["认证"])
# app.include_router(users.router, prefix="/users", tags=["用户"])
# app.include_router(families.router, prefix="/families", tags=["家族"])
# app.include_router(members.router, prefix="/members", tags=["成员"])
# app.include_router(relations.router, prefix="/relations", tags=["关系"])
# app.include_router(canvas.router, prefix="/canvas", tags=["画布树图"])
# app.include_router(books.router, prefix="/books", tags=["图书"])
# app.include_router(history.router, prefix="/history", tags=["历史版本"])
# app.include_router(payments.router, prefix="/payments", tags=["支付"])
# app.include_router(matching.router, prefix="/matching", tags=["智能匹配"])

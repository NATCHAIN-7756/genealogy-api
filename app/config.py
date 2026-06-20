"""
家谱管理系统配置
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # 应用配置
    APP_NAME: str = "家谱管理系统"
    APP_ENV: str = "development"
    APP_VERSION: str = "0.1.0"
    SCALE_VERSION: str = "v10.0"

    # 数据库配置
    DATABASE_URL: str = "mysql+aiomysql://root:password@localhost:3306/genealogy"

    # Redis配置
    REDIS_URL: str = "redis://localhost:6379/0"

    # JWT配置
    JWT_SECRET_KEY: str = "your-secret-key-change-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7天

    # 微信配置
    WECHAT_APP_ID: str = ""
    WECHAT_APP_SECRET: str = ""

    # 微信支付配置
    WECHAT_PAY_MCH_ID: str = ""
    WECHAT_PAY_API_KEY: str = ""
    WECHAT_PAY_NOTIFY_URL: str = ""

    # CORS配置
    CORS_ORIGINS: list[str] = ["http://localhost:3000", "http://localhost:8080"]

    # 文件存储
    UPLOAD_DIR: str = "./storage/uploads"
    BOOK_DIR: str = "./storage/books"
    SNAPSHOT_DIR: str = "./storage/snapshots"


settings = Settings()

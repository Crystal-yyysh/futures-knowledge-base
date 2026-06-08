"""
核心配置模块 - 支持本地和云部署
"""
from typing import List
import os
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """应用配置"""
    
    # 应用
    app_name: str = "FuturesKnowledgeBase"
    app_version: str = "1.0.0"
    debug: bool = False
    secret_key: str = "change-this-secret-key-in-production"
    
    # 数据库（Render会设置DATABASE_URL）
    database_url: str = ""
    
    # 如果没有DATABASE_URL，则使用下面的独立配置（本地Docker用）
    postgres_host: str = "localhost"
    postgres_port: int = 5432
    postgres_user: str = "futures_kb"
    postgres_password: str = "futures_kb_password"
    postgres_db: str = "futures_kb"
    
    # Redis（Render会设置REDIS_URL）
    redis_url: str = ""
    redis_host: str = "localhost"
    redis_port: int = 6379
    redis_password: str = ""
    redis_db: int = 0
    
    # MinIO
    minio_endpoint: str = "localhost:9000"
    minio_access_key: str = "minioadmin"
    minio_secret_key: str = "minioadmin"
    minio_bucket: str = "futures-kb"
    minio_secure: bool = False
    
    # JWT
    jwt_secret_key: str = "change-this-jwt-secret-key"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 1440
    
    # Embedding
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    embedding_dimension: int = 384
    bm25_k1: float = 1.5
    bm25_b: float = 0.75
    rrf_k: int = 60
    
    # CORS
    cors_origins: str = "*"
    
    # 日志
    log_level: str = "INFO"
    
    @property
    def resolved_database_url(self) -> str:
        """解析后的数据库URL"""
        if self.database_url:
            return self.database_url
        return f"postgresql+asyncpg://{self.postgres_user}:{self.postgres_password}@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
    
    @property
    def sync_database_url(self) -> str:
        """同步数据库连接URL"""
        if self.database_url:
            # 替换asyncpg为psycopg2
            return self.database_url.replace("postgresql+asyncpg", "postgresql")
        return f"postgresql://{self.postgres_user}:{self.postgres_password}@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
    
    @property
    def resolved_redis_url(self) -> str:
        """解析后的Redis URL"""
        if self.redis_url:
            return self.redis_url
        if self.redis_password:
            return f"redis://:{self.redis_password}@{self.redis_host}:{self.redis_port}/{self.redis_db}"
        return f"redis://{self.redis_host}:{self.redis_port}/{self.redis_db}"
    
    @property
    def cors_origins_list(self) -> List[str]:
        """CORS origins列表"""
        return ["*"]
    
    class Config:
        env_file = ".env"
        extra = "ignore"


@lru_cache()
def get_settings() -> Settings:
    """获取配置单例"""
    return Settings()
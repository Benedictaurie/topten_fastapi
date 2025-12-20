# app/core/config.py
import os
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field
from typing import Optional


class Settings(BaseSettings):
    # Project Info
    PROJECT_NAME: str = Field(default="SOA TOPTEN", env="PROJECT_NAME")
    VERSION: str = Field(default="1.0.1", env="VERSION")
    API_V1_STR: str = Field(default="/api/v1", env="API_V1_STR")
    
    # Database
    DATABASE_URL: str = Field(
        default="mysql+aiomysql://root:@localhost:3306/db_topten_soa",
        env="DATABASE_URL"
    )
    
    # JWT Configuration
    SECRET_KEY: str = Field(
        default="b2f2c85af433650ca2c67455bc7f7145a985d4b6bf9138dcbb3def581adcd526",
        env="SECRET_KEY"
    )
    REFRESH_SECRET_KEY: str = Field(
        default="5ae70d12f2d085fc7b59cdcfb8c66b2bea9af8ec1951d562f78859e41194aaab",
        env="REFRESH_SECRET_KEY"
    )
    ALGORITHM: str = Field(default="HS512", env="ALGORITHM")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=30, env="ACCESS_TOKEN_EXPIRE_MINUTES")
    REFRESH_TOKEN_EXPIRE_DAYS: int = Field(default=7, env="REFRESH_TOKEN_EXPIRE_DAYS")
    
    # Kafka Configuration
    KAFKA_NETWORK: str = Field(default="127.0.0.1:19092", env="KAFKA_NETWORK")
    TOPIC_NAME: str = Field(default="event-stream-topten", env="TOPIC_NAME")
    
    # Security
    DEBUG: bool = Field(default=False, env="DEBUG")
    ALLOWED_HOSTS: list = Field(default=["*"], env="ALLOWED_HOSTS")
    CORS_ORIGINS: list = Field(default=["*"], env="CORS_ORIGINS")
    
    # Optional: Application settings
    PAGINATION_LIMIT: int = Field(default=100, env="PAGINATION_LIMIT")
    DEFAULT_PAGE_SIZE: int = Field(default=20, env="DEFAULT_PAGE_SIZE")
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )


# Global settings instance
settings = Settings()
import os
from typing import AsyncGenerator

from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.pool import NullPool

from supabase import create_client, Client

from dotenv import load_dotenv

load_dotenv()

# Supabase 연동
url: str = os.environ.get("SUPABASE_URL")
key: str = os.environ.get("SUPABASE_KEY")
supabase: Client = create_client(url, key)


# DB 세션 초기화
db_url = os.environ.get("DATABASE_URL_ASYNC")
engine = create_async_engine(
    db_url,
    poolclass=NullPool,
    connect_args={"statement_cache_size": 0},
    pool_pre_ping=True,
)
SessionLocal = sessionmaker(
    bind=engine, class_=AsyncSession, autocommit=False, autoflush=False
)


# Base 모델 정의
Base = declarative_base()


# DI(Dependency Injection)로 세션 관리
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with SessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            session.close()

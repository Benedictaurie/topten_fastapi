# app/core/database.py
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import declarative_base
from sqlalchemy.pool import NullPool
from app.core.config import settings

# Create async engine
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=True,  # Set to False in production
    future=True,
    poolclass=NullPool,  # Optional: for better async performance
    pool_pre_ping=True,  # Verify connections before using
    max_overflow=10,  # Maximum connections
    pool_size=5,  # Connection pool size
)

# Create async session factory
SessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)

# Base class for models
Base = declarative_base()


async def get_db() -> AsyncSession:
    """
    Dependency untuk mendapatkan database session.
    Digunakan di FastAPI Dependency Injection.
    """
    async with SessionLocal() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def init_db():
    """
    Inisialisasi database (membuat semua tabel).
    Panggil fungsi ini saat aplikasi start.
    """
    async with engine.begin() as conn:
        # Buat semua tabel yang belum ada
        await conn.run_sync(Base.metadata.create_all)


async def close_db():
    """
    Menutup koneksi database.
    Panggil fungsi ini saat aplikasi shutdown.
    """
    await engine.dispose()
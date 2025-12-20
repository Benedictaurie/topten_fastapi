from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.core.config import settings
from app.core.middleware import setup_middlewares
from app.api.v1.router import api_router
from app.core.database import init_db, close_db
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO if settings.DEBUG else logging.WARNING,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager untuk handling startup dan shutdown events.
    """
    # Startup
    logger.info("Starting SOA TOPTEN API Service...")
    logger.info(f"Project: {settings.PROJECT_NAME} v{settings.VERSION}")
    logger.info(f"Database URL: {settings.DATABASE_URL[:30]}...")
    
    try:
        # Initialize database
        await init_db()
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error(f"Database initialization failed: {str(e)}")
        raise
    
    yield  # Aplikasi berjalan
    
    # Shutdown
    logger.info("Shutting down SOA TOPTEN API Service...")
    await close_db()
    logger.info("Database connections closed")


def create_application() -> FastAPI:
    """
    Factory function untuk membuat instance FastAPI.
    """
    app = FastAPI(
        title=settings.PROJECT_NAME,
        version=settings.VERSION,
        description="SOA TOPTEN - API Service for Top Ten Application",
        docs_url=f"{settings.API_V1_STR}/docs" if settings.DEBUG else None,
        redoc_url=f"{settings.API_V1_STR}/redoc" if settings.DEBUG else None,
        openapi_url=f"{settings.API_V1_STR}/openapi.json" if settings.DEBUG else None,
        lifespan=lifespan,
    )
    
    # Setup CORS (harus diletakkan sebelum middleware lainnya)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
        expose_headers=["X-Process-Time", "X-Total-Count", "Content-Disposition"],
    )
    
    # Setup semua middleware lainnya
    setup_middlewares(app)
    
    # Include API router
    app.include_router(
        api_router,
        prefix=settings.API_V1_STR,
        tags=["api-v1"]
    )
    
    # Health check endpoint
    @app.get("/", include_in_schema=False)
    async def root():
        return {
            "message": f"Welcome to {settings.PROJECT_NAME}",
            "version": settings.VERSION,
            "docs": f"{settings.API_V1_STR}/docs" if settings.DEBUG else "disabled",
            "status": "healthy"
        }
    
    @app.get(f"{settings.API_V1_STR}/health", tags=["health"])
    async def health_check():
        """Health check endpoint untuk monitoring"""
        return {
            "status": "healthy",
            "service": settings.PROJECT_NAME,
            "version": settings.VERSION,
            "database": "connected"  # Anda bisa tambahkan check koneksi database
        }
    
    return app


# Buat instance aplikasi
app = create_application()


# Untuk development: run langsung dengan python
if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",  # Listen pada semua interface
        port=8000,
        reload=settings.DEBUG,  # Auto reload hanya di mode debug
        log_level="info" if settings.DEBUG else "warning",
        access_log=True,
    )
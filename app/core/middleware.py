# app/core/middleware.py
from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.middleware.cors import CORSMiddleware
from jose import JWTError
from app.core.auth import verify_access_token
from app.core.config import settings
import time
import logging

logger = logging.getLogger(__name__)

# Definisikan routes yang perlu dilindungi
PROTECTED_PATHS = [
    "/api/v1/users",
    "/api/v1/profile",
    "/api/v1/admin",
]

# Routes yang tidak perlu authentication (public)
PUBLIC_PATHS = [
    "/api/v1/auth/login",
    "/api/v1/auth/register",
    "/api/v1/auth/refresh",
    "/api/v1/docs",
    "/api/v1/redoc",
    "/openapi.json",
]


class JWTAuthMiddleware(BaseHTTPMiddleware):
    """Middleware untuk authentication JWT"""
    
    async def dispatch(self, request: Request, call_next):
        # Skip untuk public paths
        if any(request.url.path.startswith(path) for path in PUBLIC_PATHS):
            return await call_next(request)
        
        # Periksa apakah path termasuk protected
        is_protected = any(request.url.path.startswith(path) for path in PROTECTED_PATHS)
        
        if is_protected:
            auth_header = request.headers.get("Authorization")
            
            if not auth_header or not auth_header.startswith("Bearer "):
                return JSONResponse(
                    status_code=401,
                    content={
                        "detail": "Missing or invalid Authorization header",
                        "error_code": "AUTH_HEADER_MISSING"
                    },
                    headers={"WWW-Authenticate": "Bearer"}
                )
            
            token = auth_header.split(" ")[1]
            
            try:
                # Verify token
                payload = verify_access_token(token)
                
                # Tambahkan user info ke request state
                request.state.user_id = payload.get("sub")
                request.state.user_role = payload.get("role")
                request.state.token_payload = payload
                
            except JWTError as e:
                logger.error(f"JWT Error: {str(e)}")
                return JSONResponse(
                    status_code=401,
                    content={
                        "detail": "Invalid or expired access token",
                        "error_code": "TOKEN_INVALID"
                    },
                    headers={"WWW-Authenticate": "Bearer"}
                )
        
        return await call_next(request)


class LoggingMiddleware(BaseHTTPMiddleware):
    """Middleware untuk logging request dan response"""
    
    async def dispatch(self, request: Request, call_next):
        start_time = time.time()
        
        # Log request
        logger.info(f"Request: {request.method} {request.url.path}")
        
        # Process request
        response = await call_next(request)
        
        # Calculate process time
        process_time = time.time() - start_time
        
        # Log response
        logger.info(
            f"Response: {request.method} {request.url.path} "
            f"Status: {response.status_code} "
            f"Duration: {process_time:.3f}s"
        )
        
        # Add header
        response.headers["X-Process-Time"] = str(process_time)
        
        return response


class CORSMiddlewareConfig:
    """Konfigurasi CORS Middleware"""
    
    @staticmethod
    def get_config():
        return {
            "allow_origins": settings.CORS_ORIGINS,
            "allow_credentials": True,
            "allow_methods": ["*"],
            "allow_headers": ["*"],
            "expose_headers": ["X-Process-Time", "X-Total-Count"],
        }


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Middleware untuk menambahkan security headers"""
    
    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)
        
        # Tambahkan security headers
        security_headers = {
            "X-Content-Type-Options": "nosniff",
            "X-Frame-Options": "DENY",
            "X-XSS-Protection": "1; mode=block",
            "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
            "Content-Security-Policy": "default-src 'self'",
            "Referrer-Policy": "strict-origin-when-cross-origin",
        }
        
        for header, value in security_headers.items():
            response.headers[header] = value
        
        return response


def setup_middlewares(app):
    """Setup semua middleware untuk aplikasi"""
    
    # CORS Middleware (harus pertama)
    app.add_middleware(
        CORSMiddleware,
        **CORSMiddlewareConfig.get_config()
    )
    
    # Security Headers
    if not settings.DEBUG:
        app.add_middleware(SecurityHeadersMiddleware)
    
    # Logging
    app.add_middleware(LoggingMiddleware)
    
    # JWT Authentication
    app.add_middleware(JWTAuthMiddleware)
    
    return app

# app/core/auth.py
from datetime import datetime, timedelta
from typing import Optional
from jose import jwt, JWTError
from app.core.config import settings


def create_access_token(data: dict) -> str:
    """Membuat access token JWT"""
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire, "iat": datetime.utcnow(), "type": "access"})
    encoded_jwt = jwt.encode(
        to_encode, 
        settings.SECRET_KEY, 
        algorithm=settings.ALGORITHM
    )
    return encoded_jwt


def create_refresh_token(data: dict) -> str:
    """Membuat refresh token JWT"""
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode.update({"exp": expire, "iat": datetime.utcnow(), "type": "refresh"})
    encoded_jwt = jwt.encode(
        to_encode, 
        settings.REFRESH_SECRET_KEY, 
        algorithm=settings.ALGORITHM
    )
    return encoded_jwt


def verify_access_token(token: str) -> dict:
    """Memverifikasi access token"""
    try:
        payload = jwt.decode(
            token, 
            settings.SECRET_KEY, 
            algorithms=[settings.ALGORITHM]
        )
        if payload.get("type") != "access":
            raise JWTError("Token type mismatch")
        return payload
    except JWTError:
        raise JWTError("Invalid access token")


def verify_refresh_token(token: str) -> dict:
    """Memverifikasi refresh token"""
    try:
        payload = jwt.decode(
            token, 
            settings.REFRESH_SECRET_KEY, 
            algorithms=[settings.ALGORITHM]
        )
        if payload.get("type") != "refresh":
            raise JWTError("Token type mismatch")
        return payload
    except JWTError:
        raise JWTError("Invalid refresh token")


def get_token_expiry(token: str, is_refresh: bool = False) -> datetime:
    """Mendapatkan waktu kedaluwarsa token"""
    try:
        if is_refresh:
            payload = verify_refresh_token(token)
        else:
            payload = verify_access_token(token)
        return datetime.fromtimestamp(payload["exp"])
    except JWTError:
        raise JWTError("Cannot get token expiry")
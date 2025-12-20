# app/core/security.py
import bcrypt
from passlib.context import CryptContext
from typing import Union
import re

# Untuk hashing password
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """
    Hash password menggunakan bcrypt.
    
    Args:
        password: Password plain text
    
    Returns:
        Password yang sudah di-hash
    """
    salt = bcrypt.gensalt(rounds=12)
    hashed = bcrypt.hashpw(password.encode("utf-8"), salt)
    return hashed.decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verifikasi password dengan hash.
    
    Args:
        plain_password: Password plain text
        hashed_password: Password yang sudah di-hash
    
    Returns:
        True jika password cocok, False jika tidak
    """
    try:
        return bcrypt.checkpw(
            plain_password.encode("utf-8"),
            hashed_password.encode("utf-8")
        )
    except Exception:
        return False


def validate_password_strength(password: str) -> Union[bool, str]:
    """
    Validasi kekuatan password.
    
    Requirements:
    - Minimal 8 karakter
    - Minimal 1 huruf besar
    - Minimal 1 huruf kecil
    - Minimal 1 angka
    - Minimal 1 simbol
    
    Args:
        password: Password untuk divalidasi
    
    Returns:
        True jika valid, string error message jika tidak
    """
    if len(password) < 8:
        return "Password must be at least 8 characters long"
    
    if not re.search(r"[A-Z]", password):
        return "Password must contain at least one uppercase letter"
    
    if not re.search(r"[a-z]", password):
        return "Password must contain at least one lowercase letter"
    
    if not re.search(r"\d", password):
        return "Password must contain at least one number"
    
    if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
        return "Password must contain at least one special character"
    
    return True


def generate_api_key() -> str:
    """
    Generate API key yang aman.
    """
    import secrets
    import hashlib
    
    random_bytes = secrets.token_bytes(32)
    api_key = hashlib.sha256(random_bytes).hexdigest()
    return f"sk_{api_key}"
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from pydantic import BaseModel, EmailStr

from app.core.database import get_db
from app.core.auth import create_access_token, create_refresh_token, verify_access_token
from app.core.security import verify_password, hash_password
from app.models.user import User
from app.schemas.user import UserCreate, UserRead

router = APIRouter()


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RefreshTokenRequest(BaseModel):
    refresh_token: str


@router.post("/login", response_model=TokenResponse)
async def login(payload: LoginRequest, db: AsyncSession = Depends(get_db)):
    """
    User login dengan email dan password
    """
    query = select(User).where(
        User.email == payload.email,
        User.deleted_at.is_(None)
    )
    result = await db.execute(query)
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    # verify password
    if not verify_password(payload.password, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    # create tokens
    access_token = create_access_token({
        "sub": user.id_users, 
        "email": user.email,
        "name": user.name
    })
    refresh_token = create_refresh_token({
        "sub": user.id_users, 
        "email": user.email
    })

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
    )


@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
async def register(payload: UserCreate, db: AsyncSession = Depends(get_db)):
    """
    Register user baru
    """
    # check if email exists
    existing = await db.execute(
        select(User).where(User.email == payload.email)
    )
    if existing.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Email already registered"
        )

    # hash password
    hashed_password = hash_password(payload.password)
    
    # create new user
    new_user = User(
        name=payload.name,
        email=payload.email,
        password=hashed_password
    )

    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)

    return new_user


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(payload: RefreshTokenRequest):
    """
    Refresh access token menggunakan refresh token
    """
    try:
        from app.core.auth import verify_refresh_token, create_access_token
        
        # verify refresh token
        token_data = verify_refresh_token(payload.refresh_token)
        user_id = token_data.get("sub")
        email = token_data.get("email")
        
        if not user_id or not email:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token"
            )
        
        # create new access token
        new_access_token = create_access_token({
            "sub": user_id,
            "email": email
        })
        
        # return same refresh token (atau buat baru jika mau)
        return TokenResponse(
            access_token=new_access_token,
            refresh_token=payload.refresh_token,
        )
        
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import (
    create_access_token,
    get_current_user,
    hash_password,
    verify_password,
)
from app.db.base import get_session
from app.db.models import User
from app.db.repository import user_repo
from app.schemas.auth import (
    LoginRequest,
    RegisterRequest,
    TokenResponse,
    UserResponse,
)

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/register", response_model=UserResponse, status_code=201)
async def register(body: RegisterRequest, session: AsyncSession = Depends(get_session)):
    if await user_repo.get_by_username(session, body.username):
        raise HTTPException(status_code=409, detail="用户名已被占用")
    if await user_repo.get_by_email(session, body.email):
        raise HTTPException(status_code=409, detail="邮箱已被注册")
    user = await user_repo.create(
        session, body.username, body.email, hash_password(body.password)
    )
    return user


@router.post("/login", response_model=TokenResponse)
async def login(body: LoginRequest, session: AsyncSession = Depends(get_session)):
    # Accept either the username or the email address - people reach for both.
    identifier = body.username.strip()
    user = await user_repo.get_by_username(session, identifier)
    if user is None:
        user = await user_repo.get_by_email(session, identifier)
    if user is None or not verify_password(body.password, user.password_hash):
        # Same message either way: never reveal which half was wrong.
        raise HTTPException(status_code=401, detail="用户名或密码错误")
    return TokenResponse(access_token=create_access_token(user.id))


@router.get("/me", response_model=UserResponse)
async def me(current_user: User = Depends(get_current_user)):
    return current_user

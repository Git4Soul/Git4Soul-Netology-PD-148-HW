# app/auth.py
import bcrypt
import datetime
from fastapi import Header, HTTPException, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql import func

from models import Token, User
from config import config
from dependencies import get_db_session
from typing import Optional


def hash_password(password: str) -> str:
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode(), salt)
    return hashed.decode()


def check_password(password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(password.encode(), hashed_password.encode())

async def check_token(
        token: Optional[str] = Header(None, alias="x-token"),
        db_session: AsyncSession = Depends(get_db_session),
) -> Token:
    if token is None:
        raise HTTPException(status_code=401, detail="Token is missing")

    expire_threshold = func.now() - datetime.timedelta(seconds=config.TOKEN_TTL)

    query = select(Token).where(
        Token.token == token,
        Token.creation_time >= expire_threshold,
    )
    token_obj = await db_session.scalar(query)

    if token_obj is None:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    return token_obj

async def get_current_user(
    token_obj: Token = Depends(check_token),
) -> User:
    return token_obj.user


async def check_admin(user: User) -> bool:
    return any(role.name == "admin" for role in user.roles)


async def require_admin(
    current_user: User = Depends(get_current_user),
):
    if not await check_admin(current_user):
        raise HTTPException(status_code=403, detail="Only for admins")
    return current_user


async def check_owner_or_admin(
    user: User,
    owner_id: int,
) -> bool:
    if await check_admin(user):
        return True
    return user.id == owner_id
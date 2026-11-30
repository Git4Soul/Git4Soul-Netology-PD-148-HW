# app/lifespan.py
from contextlib import asynccontextmanager
from fastapi import FastAPI
from sqlalchemy import select
from database import engine, Base, AsyncSessionLocal
from models import Role, User
from auth import hash_password

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Starting up...")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    #Создание ролей и дефолтных пользователей
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(Role))
        existing_roles = {r.name for r in result.scalars().all()}
        if "user" not in existing_roles:
            session.add(Role(name="user"))
        if "admin" not in existing_roles:
            session.add(Role(name="admin"))
        await session.commit()

        #Дефолтный админ
        result = await session.execute(select(User).where(User.name == "admin"))
        if not result.scalar_one_or_none():
            admin_role = await session.scalar(select(Role).where(Role.name == "admin"))
            admin_user = User(
                name="admin",
                password=hash_password("admin"),
                roles=[admin_role],
            )
            session.add(admin_user)
            await session.commit()
            print("Created default admin user: admin / admin")

        #Дефолтный пользователь
        result = await session.execute(select(User).where(User.name == "user"))
        if not result.scalar_one_or_none():
            user_role = await session.scalar(select(Role).where(Role.name == "user"))
            default_user = User(
                name="user",
                password=hash_password("user"),
                roles=[user_role],
            )
            session.add(default_user)
            await session.commit()
            print("Created default regular user: user / user")

    yield
    print("Shutting down...")
    await engine.dispose()
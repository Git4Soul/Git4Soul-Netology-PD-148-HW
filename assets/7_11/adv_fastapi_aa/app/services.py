from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

import models
import schemas
from auth import hash_password, check_password


async def add_item(
    session: AsyncSession,
    orm_model: type[models.Advertisement],
    item_data: schemas.CreateAdvertisementRequest,
    author: str,
    user_id: int | None,
) -> models.Advertisement:
    new_item = orm_model(
        **item_data.model_dump(),
        author=author,
        user_id=user_id,
    )
    session.add(new_item)
    await session.commit()
    await session.refresh(new_item)
    return new_item


async def get_item(
    session: AsyncSession,
    orm_model: type[models.Advertisement],
    item_id: int,
) -> models.Advertisement:
    stmt = select(orm_model).where(orm_model.id == item_id)
    result = await session.execute(stmt)
    item = result.scalar_one_or_none()
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"{orm_model.__name__} with id {item_id} not found",
        )
    return item


async def update_item(
    session: AsyncSession,
    orm_model: type[models.Advertisement],
    item_id: int,
    update_data: schemas.UpdateAdvertisementRequest,
) -> models.Advertisement:
    item = await get_item(session, orm_model, item_id)
    update_dict = update_data.model_dump(exclude_unset=True)
    for key, value in update_dict.items():
        setattr(item, key, value)
    await session.commit()
    await session.refresh(item)
    return item


async def delete_item(
    session: AsyncSession,
    orm_model: type[models.Advertisement],
    item_id: int,
) -> None:
    item = await get_item(session, orm_model, item_id)
    await session.delete(item)
    await session.commit()


async def search_items(
    session: AsyncSession,
    orm_model: type[models.Advertisement],
    title: str | None = None,
    author: str | None = None,
    price_min: float | None = None,
    price_max: float | None = None,
) -> list[models.Advertisement]:
    stmt = select(orm_model)
    if title:
        stmt = stmt.where(orm_model.title.ilike(f"%{title}%"))
    if author:
        stmt = stmt.where(orm_model.author.ilike(f"%{author}%"))
    if price_min is not None:
        stmt = stmt.where(orm_model.price >= price_min)
    if price_max is not None:
        stmt = stmt.where(orm_model.price <= price_max)
    result = await session.execute(stmt)
    return list(result.scalars().all())



async def get_user_by_name(session: AsyncSession, name: str) -> models.User | None:
    stmt = select(models.User).where(models.User.name == name)
    return await session.scalar(stmt)


async def get_user_by_id(session: AsyncSession, user_id: int) -> models.User | None:
    return await session.get(models.User, user_id)


async def create_user(
    session: AsyncSession,
    name: str,
    password: str,
    roles: list[models.Role] | None = None,
) -> models.User:
    existing = await get_user_by_name(session, name)
    if existing:
        raise HTTPException(status_code=409, detail="User with this name already exists")
    user = models.User(
        name=name,
        password=hash_password(password),
        roles=roles or [],
    )
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return user


async def update_user(
    session: AsyncSession,
    user_id: int,
    update_data: schemas.UpdateUserRequest,
) -> models.User:
    user = await get_user_by_id(session, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    update_dict = update_data.model_dump(exclude_unset=True)
    if "username" in update_dict:
        existing = await get_user_by_name(session, update_dict["username"])
        if existing and existing.id != user_id:
            raise HTTPException(status_code=409, detail="Username already taken")
        user.name = update_dict["username"]
    if "password" in update_dict:
        user.password = hash_password(update_dict["password"])
    await session.commit()
    await session.refresh(user)
    return user


async def delete_user(session: AsyncSession, user_id: int) -> None:
    user = await get_user_by_id(session, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    await session.delete(user)
    await session.commit()
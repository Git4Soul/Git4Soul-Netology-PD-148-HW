# app/app.py
from typing import Annotated, Optional
from fastapi import FastAPI, Depends, HTTPException, Header
from sqlalchemy.ext.asyncio import AsyncSession

import models
import schemas
from dependencies import get_db_session
from lifespan import lifespan
from services import (
    add_item, get_item, update_item, delete_item, search_items,
    get_user_by_name, get_user_by_id, create_user, update_user, delete_user,
)
from auth import (
    check_password, check_token, get_current_user,
    require_admin, check_owner_or_admin, check_admin,
)

app = FastAPI(
    title="Advertisement Service API",
    description="API для сервиса объявлений купли/продажи с ролевой моделью",
    version="0.0.2",
    lifespan=lifespan,
)

SessionDep = Annotated[AsyncSession, Depends(get_db_session)]


@app.post("/login", response_model=schemas.LoginResponse, summary="Вход и получение токена")
async def login(
    login_data: schemas.LoginRequest,
    session: SessionDep,
):
    user = await get_user_by_name(session, login_data.username)
    if not user or not check_password(login_data.password, user.password):
        raise HTTPException(status_code=401, detail="Incorrect username or password")

    token = models.Token(user_id=user.id)
    session.add(token)
    await session.commit()
    await session.refresh(token)
    return schemas.LoginResponse(id=user.id, token=token.token)


@app.post("/user", response_model=schemas.CreateUserResponse, summary="Создать пользователя")
async def register_user(
    user_data: schemas.CreateUserRequest,
    session: SessionDep,
):
    user_role = await session.scalar(
        __import__("sqlalchemy").select(models.Role).where(models.Role.name == "user")
    )
    new_user = await create_user(
        session,
        name=user_data.username,
        password=user_data.password,
        roles=[user_role] if user_role else [],
    )
    return schemas.CreateUserResponse(id=new_user.id)


@app.get("/user/{user_id}", response_model=schemas.GetUserResponse, summary="Получить пользователя по ID")
async def get_user(
    user_id: int,
    session: SessionDep,
):
    user = await get_user_by_id(session, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return schemas.GetUserResponse(**user.to_dict())


@app.patch("/user/{user_id}", response_model=schemas.GetUserResponse, summary="Обновить пользователя")
async def patch_user(
    user_id: int,
    update_data: schemas.UpdateUserRequest,
    session: SessionDep,
    current_user: models.User = Depends(get_current_user),
):
    if current_user.id != user_id and not await check_admin(current_user):
        raise HTTPException(status_code=403, detail="Access denied")
    user = await update_user(session, user_id, update_data)
    return schemas.GetUserResponse(**user.to_dict())


@app.delete("/user/{user_id}", response_model=schemas.OKResponse, summary="Удалить пользователя")
async def remove_user(
    user_id: int,
    session: SessionDep,
    current_user: models.User = Depends(get_current_user),
):
    if current_user.id != user_id and not await check_admin(current_user):
        raise HTTPException(status_code=403, detail="Access denied")
    await delete_user(session, user_id)
    return schemas.OKResponse()


@app.post("/advertisement", response_model=schemas.CreateAdvertisementResponse, summary="Создать объявление")
async def create_advertisement(
    ad_data: schemas.CreateAdvertisementRequest,
    session: SessionDep,
    current_user: models.User = Depends(get_current_user),
):
    new_ad = await add_item(
        session,
        models.Advertisement,
        ad_data,
        author=current_user.name,
        user_id=current_user.id,
    )
    return schemas.CreateAdvertisementResponse(id=new_ad.id)


@app.get("/advertisement/{advertisement_id}", response_model=schemas.GetAdvertisementResponse, summary="Получить объявление по ID")
async def get_advertisement(
    advertisement_id: int,
    session: SessionDep,
):
    ad = await get_item(session, models.Advertisement, advertisement_id)
    return schemas.GetAdvertisementResponse(**ad.to_dict())


@app.patch("/advertisement/{advertisement_id}", response_model=schemas.UpdateAdvertisementResponse, summary="Обновить объявление")
async def update_advertisement(
    advertisement_id: int,
    update_data: schemas.UpdateAdvertisementRequest,
    session: SessionDep,
    current_user: models.User = Depends(get_current_user),
):
    ad = await get_item(session, models.Advertisement, advertisement_id)
    if not await check_owner_or_admin(current_user, ad.user_id):
        raise HTTPException(status_code=403, detail="Access denied")
    updated_ad = await update_item(session, models.Advertisement, advertisement_id, update_data)
    return schemas.UpdateAdvertisementResponse(**updated_ad.to_dict())


@app.delete("/advertisement/{advertisement_id}", response_model=schemas.OKResponse, summary="Удалить объявление")
async def delete_advertisement(
    advertisement_id: int,
    session: SessionDep,
    current_user: models.User = Depends(get_current_user),
):
    ad = await get_item(session, models.Advertisement, advertisement_id)
    if not await check_owner_or_admin(current_user, ad.user_id):
        raise HTTPException(status_code=403, detail="Access denied")
    await delete_item(session, models.Advertisement, advertisement_id)
    return schemas.OKResponse()


@app.get("/advertisement", response_model=list[schemas.GetAdvertisementResponse], summary="Поиск объявлений по полям")
async def search_advertisements(
    session: SessionDep,
    title: Optional[str] = None,
    author: Optional[str] = None,
    price_min: Optional[float] = None,
    price_max: Optional[float] = None,
):
    ads = await search_items(
        session,
        models.Advertisement,
        title=title,
        author=author,
        price_min=price_min,
        price_max=price_max,
    )
    return [schemas.GetAdvertisementResponse(**ad.to_dict()) for ad in ads]
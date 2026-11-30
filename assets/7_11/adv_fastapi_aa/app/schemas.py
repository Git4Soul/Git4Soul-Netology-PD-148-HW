# app/schemas.py
from pydantic import BaseModel
from typing import Optional

class LoginRequest(BaseModel):
    username: str
    password: str


class LoginResponse(BaseModel):
    id: int
    token: str


class CreateUserRequest(BaseModel):
    username: str
    password: str


class CreateUserResponse(BaseModel):
    id: int


class GetUserResponse(BaseModel):
    id: int
    name: str
    registration_time: Optional[str] = None
    roles: list[str]


class UpdateUserRequest(BaseModel):
    username: Optional[str] = None
    password: Optional[str] = None


class OKResponse(BaseModel):
    status: str = "ok"


class CreateAdvertisementRequest(BaseModel):
    title: str
    description: Optional[str] = None
    price: float


class CreateAdvertisementResponse(BaseModel):
    id: int


class GetAdvertisementResponse(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    price: float
    author: str
    user_id: Optional[int] = None
    created_at: Optional[str] = None


class UpdateAdvertisementRequest(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None


class UpdateAdvertisementResponse(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    price: float
    author: str
    user_id: Optional[int] = None
    created_at: Optional[str] = None
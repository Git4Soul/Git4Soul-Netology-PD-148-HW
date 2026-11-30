# app/models.py
from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, ForeignKey, func, Table
from sqlalchemy.orm import relationship
from database import Base
import uuid
import datetime


user_role_relation = Table(
    "user_role_relation",
    Base.metadata,
    Column("user_id", ForeignKey("users.id"), primary_key=True),
    Column("role_id", ForeignKey("roles.id"), primary_key=True),
)


class Role(Base):
    __tablename__ = "roles"

    id = Column(Integer, primary_key=True)
    name = Column(String(50), unique=True, nullable=False)

    def to_dict(self):
        return {"id": self.id, "name": self.name}


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)
    password = Column(String(200), nullable=False)
    registration_time = Column(DateTime(timezone=True), server_default=func.now())

    roles = relationship("Role", secondary=user_role_relation, lazy="joined")
    tokens = relationship("Token", back_populates="user", cascade="all, delete-orphan")
    advertisements = relationship("Advertisement", back_populates="user")

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "registration_time": self.registration_time.isoformat() if self.registration_time else None,
            "roles": [role.name for role in self.roles],
        }


class Token(Base):
    __tablename__ = "tokens"

    id = Column(Integer, primary_key=True)
    token = Column(
        String(36),
        unique=True,
        nullable=False,
        default=lambda: str(uuid.uuid4()),
    )
    creation_time = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    user = relationship("User", back_populates="tokens", lazy="joined")

    def to_dict(self):
        return {
            "id": self.id,
            "token": self.token,
            "creation_time": self.creation_time.isoformat() if self.creation_time else None,
        }


class Advertisement(Base):
    __tablename__ = "advertisements"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(String(1000), nullable=True)
    price = Column(Float, nullable=False)
    author = Column(String(100), nullable=False)  # отображаемое имя автора
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)  # владелец
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="advertisements")

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "price": self.price,
            "author": self.author,
            "user_id": self.user_id,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
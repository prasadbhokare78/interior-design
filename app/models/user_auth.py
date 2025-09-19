from .base import *
from pydantic import BaseModel, Field, EmailStr
from typing import Optional, List
import bcrypt
from datetime import datetime

class UserAuth(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True) 
    username = Column(String(50), unique=True, nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    password_hash = Column(Text, nullable=False)
    created_at = Column(TIMESTAMP, default=datetime.utcnow)

    def hash_password(password: str) -> str:
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
        return hashed.decode('utf-8') 

    def verify_password(plain_password: str, hashed_password: str) -> bool:
        return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))


class UserAuthCreateSchema(BaseModel):
    username: str = Field(..., max_length=50, example="johndoe")
    email: str = Field(..., max_length=100, example="johndoe@email.com")
    password: str = Field(..., max_length=200, example="secret@123")

    class Config:
        from_attributes = True


class UserAuthCreateResponseSchema(BaseModel):
    id: int = Field(..., example=12)
    username: str = Field(..., max_length=50, example="johndoe")
    email: str = Field(..., max_length=100, example="johndoe@email.com")
    created_at: datetime = Field(..., example="2023-05-01T12:00:00Z")
    status: int = Field(..., example=201)
    class Config:
        from_attributes = True


class UserAuthLoginSchema(BaseModel):
    email: str = Field(..., max_length=100, example="johndoe@email.com")
    password: str = Field(..., max_length=50, example="johndoe")

    class Config:
        from_attributes = True


class UserAuthLoginResponseSchema(BaseModel):
    id: int = Field(..., example=12)
    username: str = Field(..., max_length=50, example="johndoe")
    email: str = Field(..., max_length=100, example="johndoe@email.com")
    created_at: datetime = Field(..., example="2023-05-01T12:00:00Z")
    status_code: int = Field(..., example=200)
    
    class Config:
        from_attributes = True

class CreateUserRequest(BaseModel):
    username: str
    password: str

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

    class Config:
        from_attributes = True
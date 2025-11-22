from pydantic import BaseModel, Field, EmailStr
from typing import Optional
from datetime import datetime
import uuid

class UserBase(BaseModel):
    email: EmailStr
    full_name: str
    nickname: str
    phone: str
    is_adult: bool = True

class UserCreate(UserBase):
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class User(UserBase):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    password_hash: str
    role: str = "user"  # user or admin
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
class UserResponse(BaseModel):
    id: str
    email: str
    full_name: str
    nickname: str
    phone: str
    role: str
    created_at: datetime

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse
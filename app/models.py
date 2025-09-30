from datetime import datetime
from enum import Enum
from typing import Optional
from pydantic import BaseModel, EmailStr, field_validator, ConfigDict
from sqlmodel import SQLModel, Field
import re

class UserRole(str, Enum):
    ADMIN = "admin"
    STAFF = "staff"

# Database Model
class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    username: str = Field(index=True, unique=True, min_length=6, max_length=15)
    email: str = Field(unique=True)
    password: str
    role: UserRole
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

# Pydantic Models untuk Request/Response
class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    role: UserRole
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)

class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str
    role: UserRole

    @field_validator('username')
    @classmethod
    def validate_username(cls, v):
        if len(v) < 6 or len(v) > 15:
            raise ValueError('Username must be between 6 and 15 characters')
        if not re.match(r'^[a-z0-9]+$', v):
            raise ValueError('Username must be lowercase alphanumeric only')
        return v

    @field_validator('password')
    @classmethod
    def validate_password(cls, v):
        if len(v) < 8 or len(v) > 20:
            raise ValueError('Password must be between 8 and 20 characters')
        
        if not re.search(r'[A-Z]', v):
            raise ValueError('Password must contain at least one uppercase letter')
        
        if not re.search(r'[a-z]', v):
            raise ValueError('Password must contain at least one lowercase letter')
        
        if not re.search(r'\d', v):
            raise ValueError('Password must contain at least one digit')
        
        if not re.search(r'[!@]', v):
            raise ValueError('Password must contain at least one special character (! or @)')
        
        if not re.match(r'^[A-Za-z0-9!@]+$', v):
            raise ValueError('Password can only contain alphanumeric and ! @ characters')
        
        return v

class UserUpdate(BaseModel):
    username: Optional[str] = None
    email: Optional[EmailStr] = None
    password: Optional[str] = None

    @field_validator('username')
    @classmethod
    def validate_username(cls, v):
        if v is not None:
            if len(v) < 6 or len(v) > 15:
                raise ValueError('Username must be between 6 and 15 characters')
            if not re.match(r'^[a-z0-9]+$', v):
                raise ValueError('Username must be lowercase alphanumeric only')
        return v

    @field_validator('password')
    @classmethod
    def validate_password(cls, v):
        if v is not None:
            if len(v) < 8 or len(v) > 20:
                raise ValueError('Password must be between 8 and 20 characters')
            
            if not re.search(r'[A-Z]', v):
                raise ValueError('Password must contain at least one uppercase letter')
            
            if not re.search(r'[a-z]', v):
                raise ValueError('Password must contain at least one lowercase letter')
            
            if not re.search(r'\d', v):
                raise ValueError('Password must contain at least one digit')
            
            if not re.search(r'[!@]', v):
                raise ValueError('Password must contain at least one special character (! or @)')
            
            if not re.match(r'^[A-Za-z0-9!@]+$', v):
                raise ValueError('Password can only contain alphanumeric and ! @ characters')
        
        return v

class UserAuth(BaseModel):
    user_id: int
    username: str
    role: UserRole
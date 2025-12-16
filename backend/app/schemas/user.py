"""
用户相关Pydantic数据模型
"""
from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime

class UserBase(BaseModel):
    """用户基础信息"""
    username: str
    email: EmailStr
    height: Optional[float] = None
    weight: Optional[float] = None
    bust: Optional[float] = None
    waist: Optional[float] = None
    hips: Optional[float] = None
    body_type: Optional[str] = None

class UserCreate(UserBase):
    """用户创建请求"""
    password: str

class UserUpdate(BaseModel):
    """用户更新请求"""
    username: Optional[str] = None
    email: Optional[EmailStr] = None
    height: Optional[float] = None
    weight: Optional[float] = None
    bust: Optional[float] = None
    waist: Optional[float] = None
    hips: Optional[float] = None
    body_type: Optional[str] = None

class UserResponse(UserBase):
    """用户响应"""
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    is_active: bool
    
    class Config:
        orm_mode = True

class UserPreferenceBase(BaseModel):
    """用户偏好基础信息"""
    preferred_styles: Optional[str] = None
    preferred_colors: Optional[str] = None
    preferred_seasons: Optional[str] = None
    preferred_occasions: Optional[str] = None
    budget_range: Optional[str] = None
    brand_preferences: Optional[str] = None

class UserPreferenceCreate(UserPreferenceBase):
    """用户偏好创建请求"""
    pass

class UserPreferenceUpdate(UserPreferenceBase):
    """用户偏好更新请求"""
    pass

class UserPreferenceResponse(UserPreferenceBase):
    """用户偏好响应"""
    id: int
    user_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        orm_mode = True

class UserLogin(BaseModel):
    """用户登录请求"""
    username: str
    password: str

class Token(BaseModel):
    """JWT Token响应"""
    access_token: str
    token_type: str

class TokenData(BaseModel):
    """Token数据"""
    username: Optional[str] = None

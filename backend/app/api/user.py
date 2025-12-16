"""
用户管理相关API
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from ..database import get_db
from ..models.user import User, UserPreference
from ..schemas.user import UserResponse, UserUpdate, UserPreferenceCreate, UserPreferenceUpdate, UserPreferenceResponse
from .auth import get_current_user

router = APIRouter()

@router.get("/profile", response_model=UserResponse)
async def get_user_profile(current_user: User = Depends(get_current_user)):
    """获取用户详细信息"""
    return current_user

@router.put("/profile", response_model=UserResponse)
async def update_user_profile(
    user_update: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """更新用户信息"""
    update_data = user_update.dict(exclude_unset=True)
    
    for field, value in update_data.items():
        setattr(current_user, field, value)
    
    db.commit()
    db.refresh(current_user)
    
    return current_user

@router.get("/preferences", response_model=UserPreferenceResponse)
async def get_user_preferences(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取用户偏好设置（如果不存在则自动创建默认设置）"""
    preferences = db.query(UserPreference).filter(UserPreference.user_id == current_user.id).first()
    if not preferences:
        # 自动创建默认偏好设置
        from datetime import datetime
        default_preferences = UserPreference(
            user_id=current_user.id,
            preferred_styles=None,
            preferred_colors=None,
            preferred_seasons=None,
            preferred_occasions=None,
            budget_range=None,
            brand_preferences=None,
            created_at=datetime.now(),
            updated_at=None
        )
        db.add(default_preferences)
        db.commit()
        db.refresh(default_preferences)
        return default_preferences
    return preferences

@router.post("/preferences", response_model=UserPreferenceResponse, status_code=status.HTTP_201_CREATED)
async def create_user_preferences(
    preferences: UserPreferenceCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """创建用户偏好设置"""
    # 检查是否已存在偏好设置
    existing_preferences = db.query(UserPreference).filter(UserPreference.user_id == current_user.id).first()
    if existing_preferences:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User preferences already exist"
        )
    
    db_preferences = UserPreference(
        user_id=current_user.id,
        **preferences.dict()
    )
    
    db.add(db_preferences)
    db.commit()
    db.refresh(db_preferences)
    
    return db_preferences

@router.put("/preferences", response_model=UserPreferenceResponse)
async def update_user_preferences(
    preferences_update: UserPreferenceUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """更新用户偏好设置"""
    preferences = db.query(UserPreference).filter(UserPreference.user_id == current_user.id).first()
    if not preferences:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User preferences not found"
        )
    
    update_data = preferences_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(preferences, field, value)
    
    db.commit()
    db.refresh(preferences)
    
    return preferences

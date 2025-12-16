"""
服装相关Pydantic数据模型
"""
from pydantic import BaseModel, HttpUrl
from typing import Optional, List
from datetime import datetime

class ClothingItemBase(BaseModel):
    """服装物品基础信息"""
    name: str
    description: Optional[str] = None
    category: Optional[str] = None
    subcategory: Optional[str] = None
    color: Optional[str] = None
    pattern: Optional[str] = None
    material: Optional[str] = None
    brand: Optional[str] = None
    size: Optional[str] = None

class ClothingItemCreate(ClothingItemBase):
    """服装物品创建请求"""
    image_url: HttpUrl
    cloudinary_public_id: Optional[str] = None

class ClothingItemUpdate(BaseModel):
    """服装物品更新请求"""
    name: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    subcategory: Optional[str] = None
    color: Optional[str] = None
    pattern: Optional[str] = None
    material: Optional[str] = None
    brand: Optional[str] = None
    size: Optional[str] = None
    season: Optional[str] = None
    clothing_type: Optional[str] = None
    outfit_id: Optional[int] = None

class ClothingItemResponse(ClothingItemBase):
    """服装物品响应"""
    id: int
    owner_id: int
    image_url: str
    cloudinary_public_id: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    is_active: bool
    tags: List["ClothingTagResponse"] = []
    
    class Config:
        orm_mode = True

class ClothingTagBase(BaseModel):
    """服装标签基础信息"""
    tag_type: str
    tag_value: str

class ClothingTagCreate(ClothingTagBase):
    """服装标签创建请求"""
    clothing_item_id: int

class ClothingTagResponse(ClothingTagBase):
    """服装标签响应"""
    id: int
    clothing_item_id: int
    created_at: datetime
    
    class Config:
        orm_mode = True

class FavoriteCreate(BaseModel):
    """收藏创建请求"""
    clothing_item_id: int

class FavoriteResponse(BaseModel):
    """收藏响应"""
    id: int
    user_id: int
    clothing_item_id: int
    created_at: datetime
    clothing_item: ClothingItemResponse
    
    class Config:
        orm_mode = True

class ClothingFilter(BaseModel):
    """服装筛选条件"""
    category: Optional[str] = None
    color: Optional[str] = None
    season: Optional[str] = None
    style: Optional[str] = None
    brand: Optional[str] = None
    search: Optional[str] = None

# 更新前向引用 (Pydantic 1.10.24兼容)
ClothingItemResponse.update_forward_refs()
ClothingTagResponse.update_forward_refs()
FavoriteResponse.update_forward_refs()

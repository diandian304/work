"""
用户相关数据库模型
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, Text, Boolean, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from ..database import Base

class User(Base):
    """用户基本信息表"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    
    # 身体信息
    height = Column(Float, comment="身高(cm)")
    weight = Column(Float, comment="体重(kg)")
    bust = Column(Float, comment="胸围(cm)")
    waist = Column(Float, comment="腰围(cm)")
    hips = Column(Float, comment="臀围(cm)")
    
    # 体型分类
    body_type = Column(String(20), comment="体型: pear(梨形), apple(苹果型), hourglass(沙漏型), rectangle(矩形)")
    
    # 时间戳
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    is_active = Column(Boolean, default=True)
    
    # 关联关系
    preferences = relationship("UserPreference", back_populates="user", uselist=False)
    clothing_items = relationship("ClothingItem", back_populates="owner")
    favorites = relationship("Favorite", back_populates="user")
    recommendations = relationship("RecommendationHistory", back_populates="user")
    outfits = relationship("Outfit", back_populates="user")

class UserPreference(Base):
    """用户偏好设置表"""
    __tablename__ = "user_preferences"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # 风格偏好
    preferred_styles = Column(Text, comment="偏好风格: casual, formal, sporty, elegant等")
    preferred_colors = Column(Text, comment="偏好颜色: red, blue, black, white等")
    preferred_seasons = Column(Text, comment="偏好季节: spring, summer, autumn, winter")
    
    # 场景偏好
    preferred_occasions = Column(Text, comment="偏好场合: work, party, date, travel等")
    
    # 其他偏好
    budget_range = Column(String(50), comment="预算范围")
    brand_preferences = Column(Text, comment="品牌偏好")
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # 关联关系
    user = relationship("User", back_populates="preferences")

"""
服装相关数据库模型
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, Text, Boolean, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from ..database import Base

class ClothingItem(Base):
    """服装物品表"""
    __tablename__ = "clothing_items"
    
    id = Column(Integer, primary_key=True, index=True)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # 基本信息
    name = Column(String(200), nullable=False, comment="服装名称")
    description = Column(Text, comment="描述")
    
    # 图片信息
    image_url = Column(String(500), nullable=False, comment="Cloudinary图片URL")
    cloudinary_public_id = Column(String(200), comment="Cloudinary公共ID")
    
    # 分类信息
    category = Column(String(50), comment="服装类型: top, bottom, dress, outerwear, shoes, accessories")
    subcategory = Column(String(50), comment="子类型: t-shirt, jeans, dress等")
    
    # 属性信息
    color = Column(String(30), comment="主要颜色")
    pattern = Column(String(50), comment="图案: solid, striped, floral等")
    material = Column(String(50), comment="材质: cotton, silk, denim等")
    brand = Column(String(100), comment="品牌")
    
    # 尺寸信息
    size = Column(String(20), comment="尺寸: S, M, L, XL等")
    
    # 时间戳
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    is_active = Column(Boolean, default=True)
    
    # 关联关系
    owner = relationship("User", back_populates="clothing_items")
    tags = relationship("ClothingTag", back_populates="clothing_item")
    favorites = relationship("Favorite", back_populates="clothing_item")
    outfit_items = relationship("OutfitItem", back_populates="clothing_item")

class ClothingTag(Base):
    """服装标签表"""
    __tablename__ = "clothing_tags"
    
    id = Column(Integer, primary_key=True, index=True)
    clothing_item_id = Column(Integer, ForeignKey("clothing_items.id"), nullable=False)
    
    # 标签信息
    tag_type = Column(String(30), nullable=False, comment="标签类型: season, occasion, style等")
    tag_value = Column(String(100), nullable=False, comment="标签值")
    
    # 时间戳
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # 关联关系
    clothing_item = relationship("ClothingItem", back_populates="tags")

class Favorite(Base):
    """收藏表"""
    __tablename__ = "favorites"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    clothing_item_id = Column(Integer, ForeignKey("clothing_items.id"), nullable=False)
    
    # 时间戳
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # 关联关系
    user = relationship("User", back_populates="favorites")
    clothing_item = relationship("ClothingItem", back_populates="favorites")

class RecommendationHistory(Base):
    """推荐历史表"""
    __tablename__ = "recommendations_history"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # 推荐信息
    recommendation_type = Column(String(30), nullable=False, comment="推荐类型: smart, inspiration, virtual_tryon")
    input_data = Column(Text, comment="输入数据JSON")
    result_data = Column(Text, comment="推荐结果JSON")
    
    # 用户反馈
    rating = Column(Integer, comment="评分1-5")
    feedback = Column(Text, comment="用户反馈")
    
    # 时间戳
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # 关联关系
    user = relationship("User", back_populates="recommendations")

class Outfit(Base):
    """服装组合表"""
    __tablename__ = "outfits"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # 组合信息
    name = Column(String(200), nullable=False, comment="组合名称")
    description = Column(Text, comment="组合描述")
    
    # 时间戳
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # 关联关系
    user = relationship("User", back_populates="outfits")
    items = relationship("OutfitItem", back_populates="outfit", cascade="all, delete-orphan")

class OutfitItem(Base):
    """组合服装关联表"""
    __tablename__ = "outfit_items"
    
    id = Column(Integer, primary_key=True, index=True)
    outfit_id = Column(Integer, ForeignKey("outfits.id"), nullable=False)
    clothing_item_id = Column(Integer, ForeignKey("clothing_items.id"), nullable=False)
    
    # 排序
    sort_order = Column(Integer, default=0, comment="排序顺序")
    
    # 时间戳
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # 关联关系
    outfit = relationship("Outfit", back_populates="items")
    clothing_item = relationship("ClothingItem", back_populates="outfit_items")

class RecommendationFeedback(Base):
    """推荐方案反馈表"""
    __tablename__ = "recommendation_feedback"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # 推荐方案标识（通过组合服装ID生成唯一标识）
    outfit_signature = Column(String(500), nullable=False, index=True, comment="推荐方案签名（排序后的服装ID组合）")
    
    # 反馈类型
    is_liked = Column(Boolean, nullable=False, comment="是否喜欢: True=喜欢, False=不喜欢")
    
    # 时间戳
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # 关联关系
    user = relationship("User")

class ImageClassificationCorrection(Base):
    """图片分类纠正记录表（用于学习用户纠正的分类）"""
    __tablename__ = "image_classification_corrections"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    
    # 图片标识（使用图片哈希值来识别同一张图片）
    image_hash = Column(String(64), nullable=False, index=True, comment="图片哈希值（MD5）")
    
    # 用户纠正的分类信息
    corrected_category = Column(String(50), nullable=False, comment="用户纠正的服装类型")
    corrected_detailed_category = Column(String(50), comment="用户纠正的详细类型（如short_sleeve）")
    
    # 原始AI识别的结果（用于对比学习）
    original_category = Column(String(50), comment="AI原始识别的类型")
    original_detailed_category = Column(String(50), comment="AI原始识别的详细类型")
    
    # 时间戳
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # 关联关系
    user = relationship("User")

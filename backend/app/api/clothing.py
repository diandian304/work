"""
服装管理相关API
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import List, Optional
import json

from ..database import get_db
from ..models.user import User
from ..models.clothing import ClothingItem, ClothingTag, Favorite, Outfit, OutfitItem
from ..schemas.clothing import (
    ClothingItemCreate, ClothingItemResponse, ClothingItemUpdate,
    ClothingTagCreate, ClothingTagResponse, FavoriteCreate, FavoriteResponse,
    ClothingFilter
)
from .auth import get_current_user
from ..services.cloudinary_service import CloudinaryService
from ..services.ml_service import ClothingClassificationService

router = APIRouter()

@router.post("/upload", response_model=ClothingItemResponse, status_code=status.HTTP_201_CREATED)
async def upload_clothing_item(
    file: UploadFile = File(...),
    name: str = Form(...),
    description: Optional[str] = Form(None),
    category: Optional[str] = Form(None),
    subcategory: Optional[str] = Form(None),
    color: Optional[str] = Form(None),
    pattern: Optional[str] = Form(None),
    material: Optional[str] = Form(None),
    brand: Optional[str] = Form(None),
    size: Optional[str] = Form(None),
    season: Optional[str] = Form(None),
    clothing_type: Optional[str] = Form(None),
    outfit_id: Optional[int] = Form(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """上传服装图片"""
    try:
        # 验证文件类型
        if not file.content_type.startswith('image/'):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="只支持图片文件"
            )
        
        # 保存临时文件
        import tempfile
        import os
        
        # 根据文件扩展名确定后缀
        file_ext = '.jpg'
        if file.filename:
            ext = os.path.splitext(file.filename)[1].lower()
            if ext in ['.jpg', '.jpeg', '.png', '.gif', '.webp']:
                file_ext = ext if ext != '.jpeg' else '.jpg'
        
        # 确保使用二进制模式写入
        with tempfile.NamedTemporaryFile(delete=False, suffix=file_ext, mode='wb') as tmp_file:
            content = await file.read()
            tmp_file.write(content)
            tmp_file_path = tmp_file.name
        
        try:
            # 使用异步处理，提高性能
            import asyncio
            from concurrent.futures import ThreadPoolExecutor
            
            # 上传到Cloudinary（异步）
            cloudinary_service = CloudinaryService()
            
            # AI分类识别
            ml_service = ClothingClassificationService()
            
            # 使用线程池执行器并行处理（Python 3.9兼容）
            loop = asyncio.get_event_loop()
            executor = ThreadPoolExecutor(max_workers=2)
            
            # 并行执行上传和AI识别
            upload_result, classification_result = await asyncio.gather(
                loop.run_in_executor(executor, cloudinary_service.upload_image, tmp_file_path, True),
                loop.run_in_executor(executor, ml_service.classify_clothing, tmp_file_path)
            )
            
            executor.shutdown(wait=False)
            
            # 创建服装记录
            db_clothing = ClothingItem(
                owner_id=current_user.id,
                name=name,
                description=description,
                image_url=upload_result["secure_url"],
                cloudinary_public_id=upload_result["public_id"],
                category=category or classification_result.get("category"),
                subcategory=subcategory,
                color=color or classification_result.get("color"),
                pattern=pattern,
                material=material,
                brand=brand,
                size=size
            )
            
            db.add(db_clothing)
            db.commit()
            db.refresh(db_clothing)
            
            # 添加AI识别的标签
            if classification_result.get("category"):
                category_tag = ClothingTag(
                    clothing_item_id=db_clothing.id,
                    tag_type="category",
                    tag_value=classification_result["category"]
                )
                db.add(category_tag)
            
            if classification_result.get("color"):
                color_tag = ClothingTag(
                    clothing_item_id=db_clothing.id,
                    tag_type="color",
                    tag_value=classification_result["color"]
                )
                db.add(color_tag)
            
            if classification_result.get("style"):
                style_tag = ClothingTag(
                    clothing_item_id=db_clothing.id,
                    tag_type="style",
                    tag_value=classification_result["style"]
                )
                db.add(style_tag)
            
            # 添加上传时指定的季节标签
            if season:
                season_tag = ClothingTag(
                    clothing_item_id=db_clothing.id,
                    tag_type="season",
                    tag_value=season
                )
                db.add(season_tag)
            
            # 添加类型标签（如果提供了clothing_type）
            if clothing_type:
                type_tag = ClothingTag(
                    clothing_item_id=db_clothing.id,
                    tag_type="type",
                    tag_value=clothing_type
                )
                db.add(type_tag)
            
            # 如果指定了组合，添加到组合中
            if outfit_id:
                from ..models.clothing import Outfit, OutfitItem
                outfit = db.query(Outfit).filter(
                    Outfit.id == outfit_id,
                    Outfit.user_id == current_user.id
                ).first()
                if outfit:
                    outfit_item = OutfitItem(
                        outfit_id=outfit_id,
                        clothing_item_id=db_clothing.id,
                        sort_order=0
                    )
                    db.add(outfit_item)
            
            db.commit()
            
            return db_clothing
            
        finally:
            # 清理临时文件
            os.unlink(tmp_file_path)
            
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"上传失败: {str(e)}"
        )

# ==================== 组合（Outfit）相关API ====================

@router.post("/outfits", status_code=status.HTTP_201_CREATED)
async def create_outfit(
    name: str = Form(...),
    description: Optional[str] = Form(None),
    clothing_item_ids: Optional[str] = Form(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """创建服装组合"""
    outfit = Outfit(
        user_id=current_user.id,
        name=name,
        description=description
    )
    db.add(outfit)
    db.commit()
    db.refresh(outfit)
    
    # 添加服装到组合
    if clothing_item_ids:
        item_ids = [int(id.strip()) for id in clothing_item_ids.split(',') if id.strip()]
        for idx, item_id in enumerate(item_ids):
            # 验证服装是否属于当前用户
            clothing_item = db.query(ClothingItem).filter(
                ClothingItem.id == item_id,
                ClothingItem.owner_id == current_user.id
            ).first()
            if clothing_item:
                outfit_item = OutfitItem(
                    outfit_id=outfit.id,
                    clothing_item_id=item_id,
                    sort_order=idx
                )
                db.add(outfit_item)
    
    db.commit()
    db.refresh(outfit)
    
    return {
        "id": outfit.id,
        "name": outfit.name,
        "description": outfit.description,
        "created_at": outfit.created_at
    }

@router.get("/outfits", response_model=List[dict])
async def get_outfits(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取用户的服装组合列表"""
    outfits = db.query(Outfit).filter(Outfit.user_id == current_user.id).all()
    result = []
    for outfit in outfits:
        item_count = db.query(OutfitItem).filter(OutfitItem.outfit_id == outfit.id).count()
        result.append({
            "id": outfit.id,
            "name": outfit.name,
            "description": outfit.description,
            "item_count": item_count,
            "created_at": outfit.created_at
        })
    return result

@router.get("/outfits/{outfit_id}", response_model=dict)
async def get_outfit(
    outfit_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取组合详情"""
    outfit = db.query(Outfit).filter(
        Outfit.id == outfit_id,
        Outfit.user_id == current_user.id
    ).first()
    
    if not outfit:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Outfit not found"
        )
    
    outfit_items = db.query(OutfitItem).filter(OutfitItem.outfit_id == outfit_id).all()
    clothing_items = []
    for item in outfit_items:
        clothing_item = db.query(ClothingItem).filter(ClothingItem.id == item.clothing_item_id).first()
        if clothing_item:
            clothing_items.append({
                "id": clothing_item.id,
                "name": clothing_item.name,
                "image_url": clothing_item.image_url,
                "category": clothing_item.category,
                "color": clothing_item.color
            })
    
    return {
        "id": outfit.id,
        "name": outfit.name,
        "description": outfit.description,
        "items": clothing_items,
        "created_at": outfit.created_at
    }

@router.put("/outfits/{outfit_id}")
async def update_outfit(
    outfit_id: int,
    name: Optional[str] = Form(None),
    description: Optional[str] = Form(None),
    clothing_item_ids: Optional[str] = Form(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """更新组合"""
    outfit = db.query(Outfit).filter(
        Outfit.id == outfit_id,
        Outfit.user_id == current_user.id
    ).first()
    
    if not outfit:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Outfit not found"
        )
    
    if name:
        outfit.name = name
    if description is not None:
        outfit.description = description
    
    # 更新组合中的服装
    if clothing_item_ids is not None:
        # 删除旧的关联
        db.query(OutfitItem).filter(OutfitItem.outfit_id == outfit_id).delete()
        # 添加新的关联
        if clothing_item_ids:
            item_ids = [int(id.strip()) for id in clothing_item_ids.split(',') if id.strip()]
            for idx, item_id in enumerate(item_ids):
                clothing_item = db.query(ClothingItem).filter(
                    ClothingItem.id == item_id,
                    ClothingItem.owner_id == current_user.id
                ).first()
                if clothing_item:
                    outfit_item = OutfitItem(
                        outfit_id=outfit_id,
                        clothing_item_id=item_id,
                        sort_order=idx
                    )
                    db.add(outfit_item)
    
    db.commit()
    db.refresh(outfit)
    
    return {"message": "Outfit updated successfully"}

@router.delete("/outfits/{outfit_id}")
async def delete_outfit(
    outfit_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """删除组合"""
    outfit = db.query(Outfit).filter(
        Outfit.id == outfit_id,
        Outfit.user_id == current_user.id
    ).first()
    
    if not outfit:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Outfit not found"
        )
    
    db.delete(outfit)
    db.commit()
    
    return {"message": "Outfit deleted successfully"}

@router.get("/list", response_model=List[ClothingItemResponse])
async def get_clothing_list(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500, description="每页数量，最大500"),
    category: Optional[str] = None,
    color: Optional[str] = None,
    season: Optional[str] = None,
    clothing_type: Optional[str] = None,
    search: Optional[str] = None,
    outfit_id: Optional[int] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取服装列表（支持多维度筛选）"""
    query = db.query(ClothingItem).filter(ClothingItem.owner_id == current_user.id)
    
    # 应用筛选条件
    if category:
        query = query.filter(ClothingItem.category == category)
    if color:
        query = query.filter(ClothingItem.color == color)
    if season:
        query = query.join(ClothingTag).filter(
            ClothingTag.tag_type == "season",
            ClothingTag.tag_value == season
        ).distinct()
    if clothing_type:
        query = query.join(ClothingTag).filter(
            ClothingTag.tag_type == "type",
            ClothingTag.tag_value == clothing_type
        ).distinct()
    if search:
        query = query.filter(
            (ClothingItem.name.contains(search)) |
            (ClothingItem.description.contains(search)) |
            (ClothingItem.brand.contains(search))
        )
    if outfit_id:
        query = query.join(OutfitItem).filter(OutfitItem.outfit_id == outfit_id)
    
    clothing_items = query.offset(skip).limit(limit).all()
    return clothing_items

@router.get("/{clothing_id}", response_model=ClothingItemResponse)
async def get_clothing_item(
    clothing_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取单个服装详情"""
    clothing_item = db.query(ClothingItem).filter(
        ClothingItem.id == clothing_id,
        ClothingItem.owner_id == current_user.id
    ).first()
    
    if not clothing_item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Clothing item not found"
        )
    
    return clothing_item

@router.put("/{clothing_id}", response_model=ClothingItemResponse)
async def update_clothing_item(
    clothing_id: int,
    clothing_update: ClothingItemUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """更新服装信息（支持标签和组合）"""
    clothing_item = db.query(ClothingItem).filter(
        ClothingItem.id == clothing_id,
        ClothingItem.owner_id == current_user.id
    ).first()
    
    if not clothing_item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Clothing item not found"
        )
    
    update_data = clothing_update.dict(exclude_unset=True)
    # 先处理标签和组合，从update_data中移除
    season = update_data.pop('season', None)
    clothing_type = update_data.pop('clothing_type', None)
    outfit_id = update_data.pop('outfit_id', None)
    
    # 更新基本信息
    for field, value in update_data.items():
        setattr(clothing_item, field, value)
    
    # 更新季节标签
    if season is not None:
        # 删除旧的季节标签
        db.query(ClothingTag).filter(
            ClothingTag.clothing_item_id == clothing_id,
            ClothingTag.tag_type == "season"
        ).delete()
        # 添加新的季节标签
        if season:
            season_tag = ClothingTag(
                clothing_item_id=clothing_id,
                tag_type="season",
                tag_value=season
            )
            db.add(season_tag)
    
    # 更新类型标签
    if clothing_type is not None:
        # 删除旧的类型标签
        db.query(ClothingTag).filter(
            ClothingTag.clothing_item_id == clothing_id,
            ClothingTag.tag_type == "type"
        ).delete()
        # 添加新的类型标签
        if clothing_type:
            type_tag = ClothingTag(
                clothing_item_id=clothing_id,
                tag_type="type",
                tag_value=clothing_type
            )
            db.add(type_tag)
    
    # 更新组合关联
    if outfit_id is not None:
        # 删除旧的组合关联
        db.query(OutfitItem).filter(
            OutfitItem.clothing_item_id == clothing_id
        ).delete()
        # 添加新的组合关联
        if outfit_id:
            outfit = db.query(Outfit).filter(
                Outfit.id == outfit_id,
                Outfit.user_id == current_user.id
            ).first()
            if outfit:
                outfit_item = OutfitItem(
                    outfit_id=outfit_id,
                    clothing_item_id=clothing_id,
                    sort_order=0
                )
                db.add(outfit_item)
    
    db.commit()
    db.refresh(clothing_item)
    
    return clothing_item

@router.delete("/{clothing_id}")
async def delete_clothing_item(
    clothing_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """删除服装"""
    clothing_item = db.query(ClothingItem).filter(
        ClothingItem.id == clothing_id,
        ClothingItem.owner_id == current_user.id
    ).first()
    
    if not clothing_item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Clothing item not found"
        )
    
    try:
        # 从Cloudinary删除图片
        if clothing_item.cloudinary_public_id:
            cloudinary_service = CloudinaryService()
            cloudinary_service.delete_image(clothing_item.cloudinary_public_id)
        
        # 删除相关标签
        db.query(ClothingTag).filter(ClothingTag.clothing_item_id == clothing_id).delete()
        
        # 删除收藏记录
        db.query(Favorite).filter(Favorite.clothing_item_id == clothing_id).delete()
        
        # 删除服装
        db.delete(clothing_item)
        db.commit()
        
        return {"message": "Clothing item deleted successfully"}
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"删除失败: {str(e)}"
        )

@router.post("/{clothing_id}/tags", response_model=ClothingTagResponse, status_code=status.HTTP_201_CREATED)
async def add_clothing_tag(
    clothing_id: int,
    tag: ClothingTagCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """为服装添加标签"""
    # 验证服装是否属于当前用户
    clothing_item = db.query(ClothingItem).filter(
        ClothingItem.id == clothing_id,
        ClothingItem.owner_id == current_user.id
    ).first()
    
    if not clothing_item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Clothing item not found"
        )
    
    db_tag = ClothingTag(
        clothing_item_id=clothing_id,
        **tag.dict()
    )
    
    db.add(db_tag)
    db.commit()
    db.refresh(db_tag)
    
    return db_tag

@router.get("/{clothing_id}/tags", response_model=List[ClothingTagResponse])
async def get_clothing_tags(
    clothing_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取服装标签"""
    # 验证服装是否属于当前用户
    clothing_item = db.query(ClothingItem).filter(
        ClothingItem.id == clothing_id,
        ClothingItem.owner_id == current_user.id
    ).first()
    
    if not clothing_item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Clothing item not found"
        )
    
    tags = db.query(ClothingTag).filter(ClothingTag.clothing_item_id == clothing_id).all()
    return tags

@router.post("/favorites", response_model=FavoriteResponse, status_code=status.HTTP_201_CREATED)
async def add_to_favorites(
    favorite: FavoriteCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """添加到收藏"""
    # 检查服装是否存在
    clothing_item = db.query(ClothingItem).filter(ClothingItem.id == favorite.clothing_item_id).first()
    if not clothing_item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Clothing item not found"
        )
    
    # 检查是否已收藏
    existing_favorite = db.query(Favorite).filter(
        Favorite.user_id == current_user.id,
        Favorite.clothing_item_id == favorite.clothing_item_id
    ).first()
    
    if existing_favorite:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Already in favorites"
        )
    
    db_favorite = Favorite(
        user_id=current_user.id,
        clothing_item_id=favorite.clothing_item_id
    )
    
    db.add(db_favorite)
    db.commit()
    db.refresh(db_favorite)
    
    return db_favorite

@router.get("/favorites", response_model=List[FavoriteResponse])
async def get_favorites(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取收藏列表"""
    favorites = db.query(Favorite).filter(Favorite.user_id == current_user.id).all()
    return favorites

@router.delete("/favorites/{favorite_id}")
async def remove_from_favorites(
    favorite_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """从收藏中移除"""
    favorite = db.query(Favorite).filter(
        Favorite.id == favorite_id,
        Favorite.user_id == current_user.id
    ).first()
    
    if not favorite:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Favorite not found"
        )
    
    db.delete(favorite)
    db.commit()
    
    return {"message": "Removed from favorites"}

@router.post("/analyze", status_code=status.HTTP_200_OK)
async def analyze_clothing_image(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user)
):
    """分析服装图片（不上传，仅分析）"""
    try:
        # 验证文件类型
        if not file.content_type.startswith('image/'):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="只支持图片文件"
            )
        
        # 保存临时文件
        import tempfile
        import os
        
        # 根据文件扩展名确定后缀
        file_ext = '.jpg'
        if file.filename:
            ext = os.path.splitext(file.filename)[1].lower()
            if ext in ['.jpg', '.jpeg', '.png', '.gif', '.webp']:
                file_ext = ext if ext != '.jpeg' else '.jpg'
        
        # 确保使用二进制模式
        with tempfile.NamedTemporaryFile(delete=False, suffix=file_ext, mode='wb') as tmp_file:
            content = await file.read()
            tmp_file.write(content)
            tmp_file_path = tmp_file.name
        
        try:
            # AI分类识别
            ml_service = ClothingClassificationService()
            classification_result = ml_service.classify_clothing(tmp_file_path)
            
            return {
                "analysis": classification_result,
                "suggestions": {
                    "category": classification_result.get("category"),
                    "color": classification_result.get("color"),
                    "style": classification_result.get("style"),
                    "confidence": classification_result.get("confidence", 0)
                }
            }
            
        finally:
            # 清理临时文件
            os.unlink(tmp_file_path)
            
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"分析失败: {str(e)}"
        )

@router.get("/categories")
async def get_clothing_categories():
    """获取服装分类列表"""
    return {
        "categories": [
            {"value": "top", "label": "上衣", "subcategories": ["t-shirt", "shirt", "blouse", "sweater", "hoodie"]},
            {"value": "bottom", "label": "下装", "subcategories": ["jeans", "trousers", "shorts", "skirt", "leggings"]},
            {"value": "dress", "label": "连衣裙", "subcategories": ["casual-dress", "formal-dress", "maxi-dress", "mini-dress"]},
            {"value": "outerwear", "label": "外套", "subcategories": ["jacket", "coat", "blazer", "cardigan", "vest"]},
            {"value": "shoes", "label": "鞋子", "subcategories": ["sneakers", "heels", "boots", "sandals", "flats"]},
            {"value": "accessories", "label": "配饰", "subcategories": ["bag", "hat", "scarf", "belt", "jewelry"]}
        ]
    }

@router.get("/tags/options")
async def get_tag_options():
    """获取标签选项"""
    return {
        "seasons": ["春季", "夏季", "秋季", "冬季"],
        "clothing_types": ["外套", "裙子", "上衣", "裤子", "鞋子", "配饰"],
        "occasions": ["casual", "formal", "party", "work", "date", "travel", "sport"],
        "styles": ["casual", "formal", "sporty", "romantic", "minimalist", "vintage", "bohemian"],
        "colors": ["black", "white", "red", "blue", "green", "yellow", "pink", "purple", "orange", "brown", "gray"],
        "materials": ["cotton", "silk", "denim", "leather", "wool", "polyester", "linen", "cashmere"]
    }


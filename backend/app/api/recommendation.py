
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from typing import List, Optional, Dict
from pydantic import BaseModel

from ..database import get_db
from ..models.user import User
from ..models.clothing import ClothingItem, Outfit, OutfitItem, ClothingTag, RecommendationFeedback, ImageClassificationCorrection
from .auth import get_current_user
from ..services.neo4j_service import Neo4jService
from ..services.llm_service import LLMService
from ..services.weather_service import WeatherService
from ..services.ml_service import ClothingClassificationService
from ..services.cloudinary_service import CloudinaryService
from ..services.dl_recommendation_service import DeepRecommendationService

router = APIRouter()

# 存储每个用户最近一次推荐的签名，用于避免重复推荐
# 格式: {user_id: set([signature1, signature2, ...])}
user_last_recommendations = {}

def classify_category_cn(category: str) -> str:
    """将英文类别转换为中文"""
    category_map = {
        "top": "上衣",
        "bottom": "裤子",
        "dress": "裙子",
        "outerwear": "外套",
        "shoes": "鞋子",
        "accessories": "配饰"
    }
    return category_map.get(category.lower(), category)

def classify_color_cn(color: str) -> str:

    # 如果已经是中文颜色名称（包含中文字符），直接返回
    if color and any('\u4e00' <= char <= '\u9fff' for char in color):
        return color
    
    # 旧版英文颜色到新版中文颜色的映射
    color_map = {
        "black": "纯黑色",
        "white": "纯白色",
        "brown": "深棕色",
        "red": "正红色",
        "orange": "正橙色",
        "yellow": "正黄色",
        "green": "正绿色",
        "blue": "正蓝色",
        "purple": "正紫色",
        "pink": "粉红色",
        "gray": "中灰色",
        "grey": "中灰色",
        "beige": "米色",
        "unknown": "未知颜色"
    }
    
    # 如果找到映射，返回映射后的颜色；否则返回原值
    return color_map.get(color.lower() if color else "", color if color else "未知颜色")

class SmartRecommendationRequest(BaseModel):
    """智能推荐请求"""
    weather: Optional[str] = None
    temperature: Optional[float] = None
    style: Optional[str] = None
    occasion: Optional[str] = None
    location: Optional[str] = None
    body_shape: Optional[str] = None
    preference: Optional[str] = None  # 用户偏好（如：舒适、时尚、正式等）

class InspirationRequest(BaseModel):
    """穿搭灵感请求"""
    image_url: str
    description: Optional[str] = None

class RecommendationResponse(BaseModel):
    """推荐响应"""
    outfit_id: str
    items: List[dict]
    reason: str
    confidence: float
    weather_suitability: str
    style_tags: List[str]
    outfit_signature: Optional[str] = None  # 方案签名，用于反馈

class FeedbackRequest(BaseModel):
    """反馈请求"""
    outfit_signature: str
    is_liked: bool  # True=喜欢, False=不喜欢

class AnalysisBasedRecommendationRequest(BaseModel):
    """基于分析结果的推荐请求"""
    category: str  # 服装类别
    color: str  # 颜色
    style: Optional[str] = None  # 风格
    material: Optional[str] = None  # 材质
    pattern: Optional[str] = None  # 图案
    detailed_category: Optional[str] = None  # 详细类别（如short_sleeve）

class ClassificationCorrectionRequest(BaseModel):
    """分类纠正请求"""
    image_hash: str  # 图片哈希值
    corrected_category: str  # 用户纠正的服装类型
    corrected_detailed_category: Optional[str] = None  # 用户纠正的详细类型
    original_category: Optional[str] = None
    original_detailed_category: Optional[str] = None

@router.post("/smart", response_model=List[RecommendationResponse])
async def get_smart_recommendations(
    request: SmartRecommendationRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """基于深度学习的智能推荐API"""
    try:
        # 初始化服务
        weather_service = WeatherService()
        
        # 1. 获取天气信息
        weather_info = None
        temperature = request.temperature or 20
        
        if request.location:
            try:
                weather_info = await weather_service.get_weather_by_city(request.location)
                temperature = weather_info.get("temperature", temperature)
            except:
                pass
        
        if not weather_info and request.weather:
            weather_info = {
                "weather": request.weather,
                "temperature": temperature
            }
        
        # 2. 尝试使用深度学习推荐模型
        try:
            dl_service = DeepRecommendationService()
            
            # 检查模型是否存在，如果不存在则尝试训练
            if dl_service.model is None:
                print(f"模型不存在，为用户 {current_user.id} 开始训练...")
                try:
                    dl_service.train_model(db, current_user.id, epochs=30, batch_size=16)
                except Exception as train_error:
                    print(f"模型训练失败: {train_error}，将使用规则推荐")
                    dl_service = None
            
            # 如果模型可用，使用深度学习推荐
            if dl_service and dl_service.model is not None:
                print(f"使用深度学习模型为用户 {current_user.id} 推荐")
                
                # 获取推荐结果
                recommendations = dl_service.get_recommendations(
                    db=db,
                    user_id=current_user.id,
                    weather=request.weather or (weather_info.get("weather") if weather_info else None),
                    temperature=temperature,
                    occasion=request.occasion,
                    style=request.style,
                    top_k=10
                )
                
                if recommendations and len(recommendations) > 0:
                    # 转换为API响应格式
                    recommended_outfits = []
                    llm_service = LLMService()
                    
                    for idx, rec in enumerate(recommendations[:5]):  # 取前5个
                        item = rec['item']
                        
                        # 构建搭配方案（简化版，连衣裙和裙子单独推荐）
                        outfit_items = [item]
                        
                        # 判断服装类型
                        category = (item.category or "").lower()
                        is_dress = "dress" in category or "连衣裙" in (item.name or "")
                        is_skirt = "skirt" in category or "裙子" in (item.name or "")
                        
                        # 如果不是连衣裙或裙子，尝试找搭配
                        if not is_dress and not is_skirt:
                            # 简化：如果是裤子，尝试找上衣；如果是上衣，尝试找裤子
                            compatible_items = []
                            for other_item in recommendations:
                                if other_item['item'].id == item.id:
                                    continue
                                
                                other_category = (other_item['item'].category or "").lower()
                                
                                # 裤子配上衣
                                if "bottom" in category or "pants" in category or "裤子" in (item.name or ""):
                                    if "top" in other_category or "shirt" in other_category or "上衣" in (other_item['item'].name or ""):
                                        compatible_items.append(other_item['item'])
                                        break
                                
                                # 上衣配裤子
                                elif "top" in category or "shirt" in category or "上衣" in (item.name or ""):
                                    if "bottom" in other_category or "pants" in other_category or "裤子" in (other_item['item'].name or ""):
                                        compatible_items.append(other_item['item'])
                                        break
                            
                            if compatible_items:
                                outfit_items.append(compatible_items[0])
                        
                        # 生成推荐理由
                        weather_desc = f"{temperature}°C" if weather_info else "未知温度"
                        occasion_desc = request.occasion or "通用场合"
                        style_desc = request.style or "休闲"
                        
                        reason = f"基于深度学习模型推荐，综合评分: {rec['score']:.2f}。"
                        if rec['rating'] > 0.7:
                            reason += "该服装与您的偏好高度匹配。"
                        if rec['compatibility'] > 0.7:
                            reason += "搭配兼容性良好。"
                        if rec['style_match'] > 0.7:
                            reason += "风格匹配度高。"
                        reason += f"适合{weather_desc}的{occasion_desc}场合，{style_desc}风格。"
                        
                        # 构建outfit_signature
                        outfit_ids = sorted([it.id for it in outfit_items])
                        outfit_signature = ",".join(map(str, outfit_ids))
                        
                        recommended_outfits.append({
                            "outfit_id": f"dl_outfit_{item.id}_{idx}",
                            "items": [{
                                "id": it.id,
                                "type": it.category or "未知",
                                "name": it.name,
                                "color": it.color or "未知",
                                "image_url": it.image_url
                            } for it in outfit_items],
                            "reason": reason,
                            "confidence": float(rec['score']),
                            "weather_suitability": weather_desc,
                            "style_tags": [request.style] if request.style else ["casual"],
                            "outfit_signature": outfit_signature
                        })
                    
                    # 更新用户最近推荐记录
                    if current_user.id not in user_last_recommendations:
                        user_last_recommendations[current_user.id] = set()
                    for outfit in recommended_outfits:
                        user_last_recommendations[current_user.id].add(outfit['outfit_signature'])
                    
                    return recommended_outfits
        except Exception as dl_error:
            print(f"深度学习推荐失败: {dl_error}，回退到规则推荐")
            # 继续执行下面的规则推荐逻辑
        
        # 3. 回退到原有的规则推荐逻辑
        print(f"使用规则推荐为用户 {current_user.id} 推荐")
        neo4j_service = Neo4jService()
        
        # 2. 只获取用户衣柜中的服装（包含标签信息）
        user_clothing = db.query(ClothingItem).filter(
            ClothingItem.owner_id == current_user.id,
            ClothingItem.is_active == True
        ).all()
        
        # 预加载标签信息
        clothing_tags_map = {}
        for item in user_clothing:
            tags = db.query(ClothingTag).filter(
                ClothingTag.clothing_item_id == item.id
            ).all()
            clothing_tags_map[item.id] = {
                tag.tag_type: tag.tag_value for tag in tags
            }
        
        if not user_clothing:
            neo4j_service.close()
            return []  # 如果用户没有服装，返回空列表
        
        # 获取用户反馈（喜欢和不喜欢的方案）
        disliked_signatures = set()
        liked_signatures = set()
        # 统计每个搭配方案的喜欢/不喜欢次数
        outfit_feedback_scores = {}  # {signature: score} score = 喜欢次数 - 不喜欢次数
        
        feedback_records = db.query(RecommendationFeedback).filter(
            RecommendationFeedback.user_id == current_user.id
        ).all()
        
        for feedback in feedback_records:
            signature = feedback.outfit_signature
            if feedback.is_liked:
                liked_signatures.add(signature)
                outfit_feedback_scores[signature] = outfit_feedback_scores.get(signature, 0) + 1
            else:
                disliked_signatures.add(signature)
                outfit_feedback_scores[signature] = outfit_feedback_scores.get(signature, 0) - 1
        
        # 获取用户上一次推荐的签名，用于避免重复推荐
        last_recommendation_signatures = user_last_recommendations.get(current_user.id, set())
        # 将上一次推荐的签名也加入排除列表
        excluded_signatures = disliked_signatures | last_recommendation_signatures
        
        # 3. 根据Neo4j规则进行综合推荐查询
        # 构建查询条件
        query_conditions = []
        query_params = {}
        
        # 根据天气条件查询推荐规则
        if weather_info:
            weather_condition = weather_info.get("weather", "sunny")
            # 映射天气条件到Neo4j格式
            weather_map = {
                "晴": "sunny", "晴天": "sunny", "sunny": "sunny",
                "雨": "rainy", "雨天": "rainy", "rainy": "rainy",
                "雪": "snowy", "雪天": "snowy", "snowy": "snowy",
                "云": "cloudy", "阴": "cloudy", "cloudy": "cloudy",
                "多云": "cloudy"
            }
            mapped_weather = weather_map.get(weather_condition, "sunny")
            query_conditions.append(f"weather_condition: '{mapped_weather}'")
        
        # 根据场合查询
        occasion_map = {
            "工作": "work", "商务": "business", "正式活动": "formal_event",
            "休闲": "casual", "聚会": "party", "约会": "date",
            "旅行": "travel", "运动": "sport"
        }
        if request.occasion:
            mapped_occasion = occasion_map.get(request.occasion, request.occasion)
            query_conditions.append(f"occasion: '{mapped_occasion}'")
        
        # 根据风格查询
        style_map = {
            "休闲": "casual", "正式": "formal", "运动": "sporty",
            "浪漫": "romantic", "极简": "minimalist", "复古": "vintage",
            "经典": "classic", "街头": "street"
        }
        if request.style:
            mapped_style = style_map.get(request.style, request.style)
            query_conditions.append(f"style: '{mapped_style}'")
        
        # 4. 从Neo4j获取推荐规则和服装类型
        recommended_categories = []
        recommended_colors = []
        recommended_materials = []
        
        # 根据天气获取推荐的面料和颜色
        if weather_info:
            temp = temperature
            if temp < 10:
                recommended_materials.extend(["wool", "cashmere", "fleece"])
                recommended_colors.extend(["black", "navy", "gray", "brown"])
            elif temp < 20:
                recommended_materials.extend(["cotton", "denim", "knit"])
                recommended_colors.extend(["white", "beige", "pastel"])
            else:
                recommended_materials.extend(["cotton", "linen", "silk"])
                recommended_colors.extend(["white", "light", "bright"])
        
        # 根据场合获取推荐类别（更精确的匹配）
        occasion_category_map = {
            # 正式场景 - 更详细的映射
            "工作": {
                "categories": ["suit", "blazer", "西装", "西服", "正装", "职业装", "shirt", "blouse", "dress_shirt", "衬衫"],
                "subcategories": ["西裤", "正装裤", "西装裤", "职业裤", "trousers", "pants", "dress_pants"],
                "keywords": ["西装", "西服", "正装", "职业装", "商务装", "职业套装", "工作", "商务", "办公", "职业", "正式", "衬衫", "通勤"],
                "tags": ["正式", "商务", "工作"]
            },
            "商务": {
                "categories": ["shirt", "blouse", "blazer", "suit", "西装", "衬衫"],
                "subcategories": ["trousers", "pants", "skirt", "西裤"],
                "keywords": ["商务", "职业", "正式", "西装", "正装", "商务装", "职业装"],
                "tags": ["正式", "商务"]
            },
            "正式活动": {
                "categories": ["shirt", "blouse", "dress_shirt", "blazer", "suit", "西装", "礼服"],
                "subcategories": ["trousers", "pants", "skirt", "dress", "礼服", "正装"],
                "keywords": ["正式", "正装", "礼服", "西装", "晚宴", "正式场合", "正装", "礼服"],
                "tags": ["正式", "正装"]
            },
            # 运动场景 - 更详细的运动服装类型
            "运动": {
                "categories": ["t_shirt", "tank_top", "sports_bra", "yoga_top", "athletic_shirt", "运动", "健身", "瑜伽"],
                "subcategories": ["sports_pants", "yoga_pants", "leggings", "shorts", "athletic_pants", "运动裤", "瑜伽裤", "健身裤"],
                "keywords": ["运动", "健身", "瑜伽", "跑步", "训练", "运动服", "瑜伽服", "健身服", "运动装", "训练服", "跑步服"],
                "tags": ["运动", "健身"]
            },
            # 休闲场景
            "休闲": {
                "categories": ["t_shirt", "sweater", "hoodie", "cardigan", "t恤", "毛衣", "卫衣"],
                "subcategories": ["jeans", "shorts", "casual_pants", "leggings", "牛仔裤", "短裤", "休闲裤"],
                "keywords": ["休闲", "日常", "舒适", "轻松", "休闲装", "日常装"],
                "tags": ["休闲", "日常"]
            },
            "旅行": {
                "categories": ["t_shirt", "sweater", "long_sleeve", "t恤", "长袖"],
                "subcategories": ["jeans", "comfortable_pants", "shorts", "牛仔裤", "舒适裤"],
                "keywords": ["旅行", "出游", "舒适", "轻便", "旅行装"],
                "tags": ["旅行", "休闲"]
            },
            # 聚会场景
            "聚会": {
                "categories": ["blouse", "dress_shirt", "fancy_top", "dress", "连衣裙", "衬衫"],
                "subcategories": ["dress", "skirt", "fancy_pants", "连衣裙", "裙子", "礼服裙"],
                "keywords": ["聚会", "派对", "社交", "时尚", "聚会装", "派对装"],
                "tags": ["聚会", "社交"]
            },
            "约会": {
                "categories": ["blouse", "dress_shirt", "romantic_top", "dress", "连衣裙", "衬衫"],
                "subcategories": ["dress", "skirt", "elegant_pants", "连衣裙", "裙子"],
                "keywords": ["约会", "浪漫", "优雅", "甜美", "约会装", "浪漫装"],
                "tags": ["约会", "浪漫"]
            }
        }
        
        occasion_config = {}
        if request.occasion:
            occasion_config = occasion_category_map.get(request.occasion, {})
            # 添加所有推荐类别
            if "categories" in occasion_config:
                recommended_categories.extend(occasion_config["categories"])
            if "subcategories" in occasion_config:
                recommended_categories.extend(occasion_config["subcategories"])
        
        # 服装类型判断函数（必须在筛选之前定义，因为会在筛选时被调用）
        def get_clothing_type(item):
            """判断服装的实际类型（上衣、裤子、裙子、外套、连衣裙等）"""
            category = (item.category or "").lower()
            subcategory = (item.subcategory or "").lower()
            name = (item.name or "").lower()
            
            # 连衣裙 - 优先检查名称，因为名称最准确
            if "连衣裙" in (item.name or ""):
                return "连衣裙"
            if "连衣裙" in (item.category or ""):
                return "连衣裙"
            if "dress" in category or "dress" in subcategory or "dress" in name:
                return "连衣裙"
            
            # 裙子
            if "skirt" in category or "skirt" in subcategory or "skirt" in name or "裙子" in name or "裙子" in category or "裙" in name:
                return "裙子"
            
            # 裤子
            if any(keyword in category or keyword in subcategory or keyword in name 
                   for keyword in ["pants", "trousers", "jeans", "裤子", "长裤", "短裤", "leggings"]):
                return "裤子"
            
            # 外套（优先识别西装）
            if any(keyword in category or keyword in subcategory or keyword in name 
                  for keyword in ["suit", "西装", "西服", "正装", "职业装", "blazer"]):
                return "外套"  # 西装属于外套类型
            if any(keyword in category or keyword in subcategory or keyword in name 
                  for keyword in ["outerwear", "jacket", "coat", "外套", "夹克", "大衣"]):
                return "外套"
            
            # 上衣
            if any(keyword in category or keyword in subcategory or keyword in name 
                   for keyword in ["top", "shirt", "blouse", "t_shirt", "sweater", "上衣", "衬衫", "T恤", "毛衣"]):
                return "上衣"
            
            # 默认根据category判断
            if "top" in category:
                return "上衣"
            elif "bottom" in category:
                return "裤子"
            elif "outerwear" in category:
                return "外套"
            else:
                return "其他"
        
        def is_short_sleeve(item):
            """判断服装是否是短袖"""
            name = (item.name or "").lower()
            category = (item.category or "").lower()
            subcategory = (item.subcategory or "").lower()
            
            # 检查名称中是否包含短袖相关关键词
            short_sleeve_keywords = [
                "短袖", "t恤", "t-shirt", "tshirt", "t shirt",
                "短袖t恤", "短袖衫", "短袖上衣"
            ]
            
            # 检查名称
            if any(keyword in name for keyword in short_sleeve_keywords):
                return True
            
            # 检查类别（如果类别明确是短袖相关）
            if "短袖" in category or "短袖" in subcategory:
                return True
            
            # 检查是否是T恤类型（通常T恤是短袖）
            if any(keyword in name for keyword in ["t恤", "t-shirt", "tshirt", "t shirt"]):
                return True
            
            return False
        
        # 5. 根据规则筛选用户衣柜中的服装（更精确的匹配算法）
        filtered_clothing = []
        for item in user_clothing:
            score = 0
            match_factors = []
            item_tags = clothing_tags_map.get(item.id, {})
            
            # 构建完整的文本信息用于匹配
            item_category = (item.category or "").lower()
            item_subcategory = (item.subcategory or "").lower()
            item_name = (item.name or "").lower()
            item_description = (item.description or "").lower()
            item_text = f"{item_name} {item_category} {item_subcategory} {item_description}".lower()
            
            # 1. 精确类别匹配（权重最高 0.6）
            # 对于工作场景，特别提高西装相关匹配的权重
            if recommended_categories:
                for rec_cat in recommended_categories:
                    rec_cat_lower = rec_cat.lower()
                    # 检查category、subcategory和name中是否包含推荐类别
                    if (rec_cat_lower in item_category or 
                        rec_cat_lower in item_subcategory or 
                        rec_cat_lower in item_name):
                        # 如果是工作场景且匹配到西装相关，提高权重
                        if request.occasion == "工作" and any(keyword in rec_cat_lower for keyword in ["suit", "blazer", "西装", "正装"]):
                            score += 0.8  # 提高工作场景西装匹配权重
                            match_factors.append(f"类别:{rec_cat}(工作场景优先)")
                        else:
                            score += 0.6
                            match_factors.append(f"类别:{rec_cat}")
                        break
            
            # 2. 场景专属关键词匹配（权重 0.4）
            # 对于工作场景，特别提高"西装"关键词匹配的权重
            if request.occasion and occasion_config:
                keywords = occasion_config.get("keywords", [])
                matched_keywords = []
                for keyword in keywords:
                    if keyword.lower() in item_text:
                        matched_keywords.append(keyword)
                
                if matched_keywords:
                    # 如果是工作场景且匹配到"西装"相关关键词，提高权重
                    if request.occasion == "工作" and any(kw in matched_keywords for kw in ["西装", "正装", "职业装"]):
                        score += 0.6  # 提高工作场景西装关键词匹配权重
                        match_factors.append(f"场景:{matched_keywords[0]}(工作场景优先)")
                    else:
                        score += 0.4
                        match_factors.append(f"场景:{matched_keywords[0]}")
            
            # 3. 标签匹配（权重 0.35）- 利用服装标签
            if request.occasion and occasion_config:
                occasion_tags = occasion_config.get("tags", [])
                # 检查服装的标签
                for tag_type, tag_value in item_tags.items():
                    tag_value_lower = tag_value.lower()
                    for occasion_tag in occasion_tags:
                        if occasion_tag.lower() in tag_value_lower:
                            score += 0.35
                            match_factors.append(f"标签:{tag_type}:{tag_value}")
                            break
            
            # 4. 季节标签匹配（权重 0.2）
            if weather_info:
                season_tag = item_tags.get("season", "")
                if season_tag:
                    # 根据温度判断季节
                    temp = temperature
                    current_season = None
                    if temp < 10:
                        current_season = "冬季"
                    elif temp < 20:
                        current_season = "春季" if temp < 15 else "秋季"
                    else:
                        current_season = "夏季"
                    
                    if current_season in season_tag or season_tag in current_season:
                        score += 0.2
                        match_factors.append(f"季节:{season_tag}")
            
            # 5. 颜色匹配（权重 0.15）
            if recommended_colors and item.color:
                item_color_lower = item.color.lower()
                for rec_color in recommended_colors:
                    if rec_color.lower() in item_color_lower:
                        score += 0.15
                        match_factors.append(f"颜色:{rec_color}")
                        break
            
            # 6. 风格匹配（权重 0.2）
            if request.style:
                style_keywords = {
                    "休闲": ["休闲", "casual", "日常", "舒适", "轻松"],
                    "正式": ["正式", "formal", "正装", "商务", "职业"],
                    "运动": ["运动", "sporty", "sport", "athletic", "健身", "瑜伽", "训练", "跑步", "训练服", "运动服", "瑜伽服", "健身服", "运动装", "t恤", "t-shirt", "leggings", "运动裤", "瑜伽裤", "健身裤", "短裤", "shorts"],
                    "浪漫": ["浪漫", "romantic", "甜美", "优雅", "温柔"],
                    "极简": ["极简", "minimalist", "简约", "简单", "简洁"],
                    "复古": ["复古", "vintage", "经典", "怀旧", "复古"],
                    "经典": ["经典", "classic", "传统", "优雅", "典雅"],
                    "街头": ["街头", "street", "潮流", "个性", "时尚"]
                }
                keywords = style_keywords.get(request.style, [])
                
                # 如果是"运动"风格，提高匹配权重
                if request.style == "运动":
                    matched = False
                    for keyword in keywords:
                        if keyword.lower() in item_text:
                            score += 0.4  # 提高运动风格匹配权重（从0.2提高到0.4）
                            match_factors.append(f"风格:{keyword}(运动风格优先)")
                            matched = True
                            break
                    
                    # 也检查标签中的风格
                    style_tag = item_tags.get("clothing_type", "")
                    if style_tag and any(kw.lower() in style_tag.lower() for kw in keywords):
                        score += 0.3  # 提高标签匹配权重
                        match_factors.append(f"标签风格:{style_tag}(运动)")
                else:
                    # 其他风格的正常匹配
                    for keyword in keywords:
                        if keyword.lower() in item_text:
                            score += 0.2
                            match_factors.append(f"风格:{keyword}")
                            break
                    
                    # 也检查标签中的风格
                    style_tag = item_tags.get("clothing_type", "")
                    if style_tag and any(kw.lower() in style_tag.lower() for kw in keywords):
                        score += 0.15
                        match_factors.append(f"标签风格:{style_tag}")
            
            # 7. 温度匹配（根据材质，权重 0.1）
            if weather_info and item.material:
                temp = temperature
                material = item.material.lower()
                if temp < 10:
                    if any(m in material for m in ["wool", "cashmere", "fleece", "厚", "毛", "羊毛", "羊绒"]):
                        score += 0.1
                        match_factors.append("材质:保暖")
                elif temp < 20:
                    if any(m in material for m in ["cotton", "denim", "knit", "棉", "针织"]):
                        score += 0.1
                        match_factors.append("材质:适中")
                else:
                    if any(m in material for m in ["cotton", "linen", "silk", "薄", "轻", "棉", "麻", "丝"]):
                        score += 0.1
                        match_factors.append("材质:透气")
            
            # 8. 判断服装类型（连衣裙和裙子可以单独推荐，裤子不能单独推荐）
            clothing_type = get_clothing_type(item)
            is_dress = (clothing_type == "连衣裙")
            is_skirt = (clothing_type == "裙子")
            is_pants = (clothing_type == "裤子")
            # 只有连衣裙和裙子可以单独推荐，裤子必须搭配
            can_standalone = (is_dress or is_skirt) and not is_pants
            
            # 9. 温度低于20度时不推荐裙子
            if is_skirt and temperature < 20:
                # 跳过裙子，不加入筛选列表
                continue
            
            # 9.5. 温度低于20度时不推荐短袖
            if is_short_sleeve(item) and temperature < 20:
                # 跳过短袖，不加入筛选列表
                continue
            
            # 10. 规则1：当"活动场景"或"风格"是"运动"时，不能推荐服装名称为"西装外套"和"西装裤"，且优先推荐运动服装
            is_sport_occasion = request.occasion == "运动"
            is_sport_style = request.style == "运动"
            if is_sport_occasion or is_sport_style:
                # 检查服装名称是否包含"西装外套"或"西装裤"
                item_name_lower = (item.name or "").lower()
                if "西装外套" in item_name_lower or "西装裤" in item_name_lower:
                    # 跳过名称为"西装外套"或"西装裤"的服装
                    continue
                
                # 如果是"运动"风格，检查是否是运动相关服装
                if is_sport_style:
                    # 运动服装关键词
                    sport_keywords = [
                        "运动", "健身", "瑜伽", "训练", "跑步", "训练服", "运动服", 
                        "瑜伽服", "健身服", "运动装", "t恤", "t-shirt", "tshirt",
                        "leggings", "运动裤", "瑜伽裤", "健身裤", "短裤", "shorts",
                        "sport", "athletic", "yoga", "workout", "tank", "sports"
                    ]
                    
                    # 检查服装名称、类别、子类别中是否包含运动关键词
                    item_category = (item.category or "").lower()
                    item_subcategory = (item.subcategory or "").lower()
                    item_text_for_sport = f"{item_name_lower} {item_category} {item_subcategory}".lower()
                    
                    has_sport_keyword = any(keyword in item_text_for_sport for keyword in sport_keywords)
                    
                    # 如果完全没有运动相关关键词，降低分数（但不完全排除，因为可能有其他匹配）
                    if not has_sport_keyword:
                        # 降低分数，但不完全排除（允许其他匹配项通过）
                        score *= 0.5  # 降低50%的分数
                        match_factors.append("非运动服装(降分)")
                    else:
                        # 有运动关键词，提高分数
                        score += 0.3  # 额外加分
                        match_factors.append("运动服装(加分)")
            
            # 11. 规则2：当"活动场景"是"工作"或"商务"，或者"风格"是"正式"时，只推荐同色且名称为"西装外套"和"西装裤"的服装
            is_formal_occasion = request.occasion in ["工作", "商务"]
            is_formal_style = request.style == "正式"
            if is_formal_occasion or is_formal_style:
                # 检查服装名称是否是"西装外套"或"西装裤"
                item_name_lower = (item.name or "").lower()
                is_suit_outerwear_name = "西装外套" in item_name_lower
                is_suit_pants_name = "西装裤" in item_name_lower
                if not (is_suit_outerwear_name or is_suit_pants_name):
                    # 不是"西装外套"或"西装裤"，跳过（正式场景只推荐这两种）
                    continue
                
                # 如果是"正式"风格，额外检查：必须包含"西装"相关关键词
                if is_formal_style:
                    # 确保是西装相关（更严格的检查）
                    has_suit_keyword = any(keyword in item_name_lower for keyword in [
                        "西装", "西服", "正装", "suit", "blazer"
                    ])
                    if not has_suit_keyword:
                        # 没有西装相关关键词，跳过
                        continue
            
            if score > 0.3:  # 至少匹配一个条件
                filtered_clothing.append((item, score, match_factors, can_standalone, clothing_type))
        
        # 按分数排序
        filtered_clothing.sort(key=lambda x: x[1], reverse=True)
        
        # 如果筛选后没有符合条件的服装，使用所有用户服装作为候选项（确保至少有一些推荐）
        if not filtered_clothing and user_clothing:
            # 将所有服装加入筛选列表，分数设为0.5（中等分数）
            for item in user_clothing:
                clothing_type = get_clothing_type(item)
                is_dress = (clothing_type == "连衣裙")
                is_skirt = (clothing_type == "裙子")
                is_pants = (clothing_type == "裤子")
                can_standalone = (is_dress or is_skirt) and not is_pants
                
                # 温度低于20度时不推荐裙子
                if is_skirt and temperature < 20:
                    continue
                
                # 温度低于20度时不推荐短袖
                if is_short_sleeve(item) and temperature < 20:
                    continue
                
                # 规则1：当"活动场景"或"风格"是"运动"时，不能推荐服装名称为"西装外套"和"西装裤"
                is_sport_occasion = request.occasion == "运动"
                is_sport_style = request.style == "运动"
                if is_sport_occasion or is_sport_style:
                    item_name_lower = (item.name or "").lower()
                    if "西装外套" in item_name_lower or "西装裤" in item_name_lower:
                        # 跳过名称为"西装外套"或"西装裤"的服装
                        continue
                
                # 规则：当"风格"是"正式"时，只能推荐"西装外套"或"西装裤"
                is_formal_style = request.style == "正式"
                if is_formal_style:
                    item_name_lower = (item.name or "").lower()
                    is_suit_outerwear_name = "西装外套" in item_name_lower
                    is_suit_pants_name = "西装裤" in item_name_lower
                    if not (is_suit_outerwear_name or is_suit_pants_name):
                        # 不是"西装外套"或"西装裤"，跳过（正式风格只推荐这两种）
                        continue
                
                filtered_clothing.append((item, 0.5, [], can_standalone, clothing_type))
        
        # 6. 构建搭配方案（每组固定2件）
        recommended_outfits = []
        used_items = set()
        # 用于去重，记录已推荐的服装ID组合（排序后转为元组）
        seen_outfit_combinations = set()
        
        # 辅助函数：获取服装所属的组合
        def get_outfit_for_clothing(clothing_item):
            """获取服装所属的组合，如果存在则返回组合的前2件服装"""
            outfit_items = db.query(OutfitItem).filter(
                OutfitItem.clothing_item_id == clothing_item.id
            ).all()
            
            if outfit_items:
                outfit_id = outfit_items[0].outfit_id
                outfit = db.query(Outfit).filter(
                    Outfit.id == outfit_id,
                    Outfit.user_id == current_user.id
                ).first()
                
                if outfit:
                    # 获取组合中的所有服装，按排序顺序
                    all_outfit_items = db.query(OutfitItem).filter(
                        OutfitItem.outfit_id == outfit_id
                    ).order_by(OutfitItem.sort_order).all()
                    
                    outfit_clothing = []
                    for oi in all_outfit_items:
                        clothing = db.query(ClothingItem).filter(
                            ClothingItem.id == oi.clothing_item_id,
                            ClothingItem.owner_id == current_user.id,
                            ClothingItem.is_active == True
                        ).first()
                        if clothing:
                            outfit_clothing.append(clothing)
                    
                    # 只取前2件
                    if len(outfit_clothing) >= 2:
                        return outfit, outfit_clothing[:2]
            
            return None, []
        
        # 上装+下装的搭配映射（严格规则）
        def get_compatible_category(base_type, base_category):
            """根据基础类型获取兼容的搭配类别"""
            base_cat = (base_category or "").lower()
            
            # 裤子 → 只能搭配外套或上衣
            if base_type == "裤子":
                return ["外套", "上衣"]
            
            # 裙子 → 单独推荐，不需要搭配
            if base_type == "裙子":
                return []
            
            # 连衣裙 → 单独推荐，不需要搭配
            if base_type == "连衣裙":
                return []
            
            # 外套 → 可以搭配上衣或裤子
            if base_type == "外套":
                return ["上衣", "裤子"]
            
            # 上衣 → 可以搭配裤子或外套
            if base_type == "上衣":
                return ["裤子", "外套"]
            
            # 其他类型的兼容映射
            compatibility_map = {
                "top": ["bottom", "outerwear"],
                "shirt": ["bottom", "outerwear"],
                "blouse": ["bottom", "outerwear"],
                "t_shirt": ["bottom", "outerwear"],
                "sweater": ["bottom", "outerwear"],
                "bottom": ["top", "outerwear"],
                "jeans": ["top", "outerwear"],
                "outerwear": ["top", "bottom"],
                "jacket": ["top", "bottom"],
                "blazer": ["top", "bottom"],
                "coat": ["top", "bottom"]
            }
            
            for key, values in compatibility_map.items():
                if key in base_cat:
                    return values
            
            # 默认返回
            if any(cat in base_cat for cat in ["top", "shirt", "blouse", "sweater"]):
                return ["bottom", "outerwear"]
            elif any(cat in base_cat for cat in ["outerwear", "jacket", "blazer", "coat"]):
                return ["top", "bottom"]
            else:
                return ["top", "bottom"]
        
        # 构建多组搭配（连衣裙和裙子可单独推荐，其他2件且类型不重复）
        # 优化：基于用户反馈的推荐权重系统
        # 统计每个服装的推荐次数（从历史反馈中获取）
        clothing_recommendation_count = {}
        clothing_like_count = {}  # 统计每个服装被喜欢的次数
        clothing_dislike_count = {}  # 统计每个服装被不喜欢的次数
        
        for feedback in feedback_records:
            # 解析签名中的服装ID
            try:
                item_ids = [int(id_str) for id_str in feedback.outfit_signature.split(",") if id_str.isdigit()]
                for item_id in item_ids:
                    clothing_recommendation_count[item_id] = clothing_recommendation_count.get(item_id, 0) + 1
                    if feedback.is_liked:
                        clothing_like_count[item_id] = clothing_like_count.get(item_id, 0) + 1
                    else:
                        clothing_dislike_count[item_id] = clothing_dislike_count.get(item_id, 0) + 1
            except:
                pass
        
        # 使用轮询方式，优先选择未使用过且推荐次数少的服装
        # 但考虑用户反馈：喜欢的搭配优先推荐，不喜欢的搭配降低优先级
        available_indices = list(range(len(filtered_clothing)))
        recommended_count = 0
        max_recommendations = 5
        
        while recommended_count < max_recommendations and available_indices:
            # 从可用索引中优先选择未使用且推荐次数少的
            remaining_indices = [idx for idx in available_indices if filtered_clothing[idx][0].id not in used_items]
            if not remaining_indices:
                # 如果所有服装都已使用，重置used_items（但保留已推荐的组合）
                used_items.clear()
                remaining_indices = available_indices
            
            if not remaining_indices:
                break
            
            # 计算每个候选的权重分数（考虑用户反馈）
            # 改进权重计算：优先推荐未推荐过的衣服，确保所有衣服都有机会被推荐
            def calculate_weight(idx):
                item = filtered_clothing[idx][0]
                item_id = item.id
                base_score = filtered_clothing[idx][1]  # 原始匹配分数
                rec_count = clothing_recommendation_count.get(item_id, 0)
                like_count = clothing_like_count.get(item_id, 0)
                dislike_count = clothing_dislike_count.get(item_id, 0)
                
                # 权重计算：大幅降低推荐次数惩罚，优先推荐未推荐过的衣服
                # 未推荐过的衣服（rec_count=0）会获得额外加分
                if rec_count == 0:
                    # 未推荐过的衣服，大幅加分，确保优先推荐
                    weight = base_score + 1.0 + like_count * 0.2 - dislike_count * 0.3
                else:
                    # 已推荐过的衣服，轻微惩罚，但仍有机会被推荐
                    weight = base_score - rec_count * 0.01 + like_count * 0.2 - dislike_count * 0.3
                return weight
            
            # 按权重排序，优先选择权重高的（未推荐过的会排在前面）
            remaining_indices.sort(key=lambda idx: calculate_weight(idx), reverse=True)
            
            # 改进轮询机制：确保所有衣服都能被推荐
            # 优先选择未推荐过的衣服，如果都推荐过了，则按推荐次数轮询
            import random
            if len(remaining_indices) > 1:
                # 找出所有未推荐过的衣服（推荐次数为0）
                unrecommended = [
                    idx for idx in remaining_indices
                    if clothing_recommendation_count.get(filtered_clothing[idx][0].id, 0) == 0
                ]
                
                if len(unrecommended) > 0:
                    # 优先从未推荐过的候选中选择（随机选择，确保所有未推荐的衣服都有机会）
                    selected_idx = random.choice(unrecommended)
                else:
                    # 如果所有衣服都推荐过了，按推荐次数轮询
                    # 找出推荐次数最少的候选
                    min_rec_count = min(
                        clothing_recommendation_count.get(filtered_clothing[idx][0].id, 0)
                        for idx in remaining_indices
                    )
                    
                    # 找出推荐次数最少的候选
                    least_recommended = [
                        idx for idx in remaining_indices
                        if clothing_recommendation_count.get(filtered_clothing[idx][0].id, 0) == min_rec_count
                    ]
                    
                    # 从推荐次数最少的候选中随机选择
                    selected_idx = random.choice(least_recommended)
            else:
                selected_idx = remaining_indices[0]
            
            available_indices.remove(selected_idx)
            
            outfit_items = []
            base_item, base_score, match_factors, can_standalone, base_type = filtered_clothing[selected_idx]
            
            if base_item.id in used_items:
                continue
            
            weather_desc = f"{temperature}°C" if weather_info else "未知温度"
            occasion_desc = request.occasion or "通用场合"
            style_desc = request.style or "休闲"
            
            # 连衣裙只能单独推荐（1件），无论任何条件都不能与其他服装组合
            # 裙子可以单独推荐（1件），裤子不能单独推荐
            if base_type == "连衣裙":
                # 连衣裙只能单独推荐，无论任何条件
                outfit_items = [base_item]
                used_items.add(base_item.id)
                
                reason = f"根据{weather_desc}的{occasion_desc}场合，推荐{style_desc}风格的连衣裙。"
                if len(match_factors) > 0:
                    reason += f"基于{', '.join(match_factors[:2])}匹配，"
                reason += "连衣裙是一件式单品，可单独穿着。"
                
                # 去重：检查是否已有相同服装组合的推荐
                outfit_ids = tuple(sorted([base_item.id]))
                outfit_signature = ",".join(map(str, outfit_ids))
                
                # 检查用户是否不喜欢此方案或上一次已推荐（直接跳过）
                if outfit_signature in excluded_signatures:
                    continue
                
                # 如果用户喜欢此方案，提高优先级
                is_liked = outfit_signature in liked_signatures
                feedback_score = outfit_feedback_scores.get(outfit_signature, 0)
                
                if outfit_ids not in seen_outfit_combinations:
                    seen_outfit_combinations.add(outfit_ids)
                    # 如果用户喜欢此方案，提高置信度
                    confidence_boost = 0.1 if is_liked else 0.0
                    confidence_boost += feedback_score * 0.05  # 根据反馈分数调整
                    
                    recommended_outfits.append({
                        "outfit_id": f"outfit_{base_item.id}_{recommended_count}",
                        "items": [
                            {
                                "id": base_item.id,
                                "type": base_item.category or "未知",
                                "name": base_item.name,
                                "color": base_item.color or "未知",
                                "image_url": base_item.image_url
                            }
                        ],
                        "reason": reason,
                        "confidence": min(0.95, 0.75 + base_score * 0.2 + confidence_boost),
                        "weather_suitability": weather_desc,
                        "style_tags": [request.style] if request.style else ["casual"],
                        "outfit_signature": outfit_signature  # 添加签名用于前端反馈
                    })
                    recommended_count += 1
                continue
            
            # 裙子可以单独推荐（1件），裤子不能单独推荐
            # 但是，如果风格是"正式"，裙子不能单独推荐（正式风格只推荐"西装外套"或"西装裤"）
            is_formal_style = request.style == "正式"
            if can_standalone and base_type == "裙子" and not is_formal_style:
                outfit_items = [base_item]
                used_items.add(base_item.id)
                
                reason = f"根据{weather_desc}的{occasion_desc}场合，推荐{style_desc}风格的裙子。"
                if len(match_factors) > 0:
                    reason += f"基于{', '.join(match_factors[:2])}匹配，"
                reason += "裙子是一件式单品，可单独穿着。"
                
                # 去重：检查是否已有相同服装组合的推荐
                outfit_ids = tuple(sorted([base_item.id]))
                outfit_signature = ",".join(map(str, outfit_ids))
                
                # 检查用户是否不喜欢此方案或上一次已推荐（直接跳过）
                if outfit_signature in excluded_signatures:
                    continue
                
                # 如果用户喜欢此方案，提高优先级
                is_liked = outfit_signature in liked_signatures
                feedback_score = outfit_feedback_scores.get(outfit_signature, 0)
                
                if outfit_ids not in seen_outfit_combinations:
                    seen_outfit_combinations.add(outfit_ids)
                    # 如果用户喜欢此方案，提高置信度
                    confidence_boost = 0.1 if is_liked else 0.0
                    confidence_boost += feedback_score * 0.05  # 根据反馈分数调整
                    
                    recommended_outfits.append({
                        "outfit_id": f"outfit_{base_item.id}_{recommended_count}",
                        "items": [
                            {
                                "id": base_item.id,
                                "type": base_item.category or "未知",
                                "name": base_item.name,
                                "color": base_item.color or "未知",
                                "image_url": base_item.image_url
                            }
                        ],
                        "reason": reason,
                        "confidence": min(0.95, 0.75 + base_score * 0.2 + confidence_boost),
                        "weather_suitability": weather_desc,
                        "style_tags": [request.style] if request.style else ["casual"],
                        "outfit_signature": outfit_signature  # 添加签名用于前端反馈
                    })
                    recommended_count += 1
                continue
            
            # 如果风格是"正式"，但基础服装不是"西装外套"或"西装裤"，跳过（正式风格只推荐这两种）
            # 并且正式风格必须推荐西装外套+西装裤的组合，不能单独推荐
            if is_formal_style:
                base_item_name_lower = (base_item.name or "").lower()
                base_is_suit_outerwear = "西装外套" in base_item_name_lower
                base_is_suit_pants = "西装裤" in base_item_name_lower
                base_is_suit = base_is_suit_outerwear or base_is_suit_pants
                base_item_color = (base_item.color or "").lower()
                if not base_is_suit:
                    continue
                # 继续寻找搭配
                # 标记需要寻找同色系西装搭配
                require_suit_pair = True
            else:
                require_suit_pair = False
                base_is_suit = False
                base_is_suit_outerwear = False
                base_is_suit_pants = False
                base_item_color = ""
            

            if base_type == "裤子":
                # 清除可能的单独推荐标记，强制寻找搭配
                pass

            if base_type == "连衣裙":
                # 连衣裙已经在前面单独推荐了，这里不应该再处理
                continue
            
            # 非连衣裙/裙子，需要搭配2件（且类型不能重复）
            # 检查基础服装是否属于某个组合
            outfit, outfit_clothing = get_outfit_for_clothing(base_item)
            
            if outfit and outfit_clothing and len(outfit_clothing) == 2:
                # 检查组合中是否包含连衣裙，如果包含，跳过此组合（连衣裙只能单独推荐）
                combo_types = [get_clothing_type(item) for item in outfit_clothing]
                if "连衣裙" in combo_types:
                    # 组合中包含连衣裙，跳过此组合
                    outfit_items = []
                else:
                    is_sport_occasion = request.occasion == "运动"
                    is_sport_style = request.style == "运动"
                    if is_sport_occasion or is_sport_style:
                        # 检查组合中是否包含"西装外套"或"西装裤"
                        has_suit_item = False
                        for item in outfit_clothing:
                            item_name_lower = (item.name or "").lower()
                            if "西装外套" in item_name_lower or "西装裤" in item_name_lower:
                                has_suit_item = True
                                break
                        if has_suit_item:
                            # 组合中包含"西装外套"或"西装裤"，跳过此组合
                            outfit_items = []
                    else:
                        # 验证组合中的服装类型不重复，且不能是裤子+裤子，不能是上衣+上衣，不能是外套+外套，且不能包含裙子或连衣裙
                        outfit_types = [get_clothing_type(item) for item in outfit_clothing]
                        if len(set(outfit_types)) == len(outfit_types):  # 类型不重复
                            # 如果包含裙子或连衣裙，跳过（裙子/连衣裙只能单独推荐）
                            if "裙子" in outfit_types or "连衣裙" in outfit_types:
                                outfit_items = []
                            # 不能是裤子+裤子
                            elif outfit_types.count("裤子") > 1:
                                # 不允许裤子+裤子的组合
                                outfit_items = []
                            # 不能是上衣+上衣
                            elif outfit_types.count("上衣") > 1:
                                # 不允许上衣+上衣的组合
                                outfit_items = []
                            # 不能是外套+外套
                            elif outfit_types.count("外套") > 1:
                                # 不允许外套+外套的组合
                                outfit_items = []
                            elif outfit_types.count("裤子") == 1:
                                # 如果组合中有1条裤子，检查另一件是否允许与裤子搭配
                                other_type = [t for t in outfit_types if t != "裤子"][0]
                                if other_type not in ["外套", "上衣"]:
                                    # 裤子只能搭配外套或上衣
                                    outfit_items = []
                                else:
                                    outfit_items = outfit_clothing
                                    for item in outfit_clothing:
                                        used_items.add(item.id)
                                    
                                    reason = f"根据{weather_desc}的{occasion_desc}场合，推荐您的组合「{outfit.name}」。"
                                    if outfit.description:
                                        reason += f"{outfit.description}。"
                                    reason += "这套组合符合穿搭规则的搭配原则。"
                            else:
                                # 没有裤子，正常处理
                                outfit_items = outfit_clothing
                                for item in outfit_clothing:
                                    used_items.add(item.id)
                                
                                reason = f"根据{weather_desc}的{occasion_desc}场合，推荐您的组合「{outfit.name}」。"
                                if outfit.description:
                                    reason += f"{outfit.description}。"
                                reason += "这套组合符合穿搭规则的搭配原则。"
                        else:
                            # 类型重复，清空
                            outfit_items = []
            
            if not outfit_items:
                # 不属于组合或组合类型重复，智能搭配
                outfit_items.append(base_item)
                used_items.add(base_item.id)
                
                # 获取兼容的类别（基于类型）
                compatible_types = get_compatible_category(base_type, base_item.category)

                is_formal_occasion = request.occasion in ["工作", "商务"]
                is_formal_style = request.style == "正式"
                require_matching_suit = is_formal_occasion or is_formal_style
                
                # 如果要求同色西装，检查基础服装名称是否是"西装外套"或"西装裤"
                base_item_name_lower = (base_item.name or "").lower()
                base_is_suit_outerwear = "西装外套" in base_item_name_lower
                base_is_suit_pants = "西装裤" in base_item_name_lower
                base_is_suit = base_is_suit_outerwear or base_is_suit_pants
                base_item_color = (base_item.color or "").lower()
                
                # 寻找最佳搭配的服装（确保类型不重复且匹配场景）
                best_match = None
                best_score = 0
                
                for j, (item, item_score, item_factors, item_can_standalone, item_type) in enumerate(filtered_clothing):
                    if item.id in used_items:
                        continue
                    
                    # 首先检查：如果服装名称包含"连衣裙"，直接跳过（连衣裙只能单独推荐）
                    item_name = (item.name or "").strip()
                    if "连衣裙" in item_name:
                        continue
                    
                    # 跳过连衣裙和裙子（单独推荐）
                    if item_can_standalone:
                        continue
                    
                    # 确保类型不重复，且基础服装不是连衣裙（连衣裙只能单独推荐）
                    if item_type == base_type:
                        continue
                    
                    # 如果基础是连衣裙，不能搭配其他服装（连衣裙只能单独推荐）
                    if base_type == "连衣裙":
                        continue
                    
                    # 如果候选是连衣裙，不能与基础服装搭配（连衣裙只能单独推荐）
                    if item_type == "连衣裙":
                        continue
                    
                    # 检查：如果基础是裤子或上衣，不能选择连衣裙
                    if base_type in ["裤子", "上衣"] and item_type == "连衣裙":
                        continue  # 如果已有裤子或上衣，不能添加连衣裙
                    
                    # 检查：如果基础是短袖，不能选择连衣裙
                    if is_short_sleeve(base_item) and item_type == "连衣裙":
                        continue  # 如果已有短袖，不能添加连衣裙
                    
                    # 检查：如果基础是连衣裙，不能选择裤子或上衣
                    if base_type == "连衣裙" and item_type in ["裤子", "上衣"]:
                        continue  # 如果已有连衣裙，不能添加裤子或上衣
                    
                    # 检查：如果基础是连衣裙，不能选择短袖
                    if base_type == "连衣裙" and is_short_sleeve(item):
                        continue  # 如果已有连衣裙，不能添加短袖
                    
                    # 特别检查：不能是上衣+上衣（如果基础是上衣，候选不能是上衣）
                    if base_type == "上衣" and item_type == "上衣":
                        continue
                    
                    # 特别检查：不能是外套+外套（如果基础是外套，候选不能是外套）
                    if base_type == "外套" and item_type == "外套":
                        continue
                    
                    # 规则2：如果要求同色西装，确保搭配的也是同色且名称为"西装外套"或"西装裤"
                    # 正式风格必须是一套西装（西装外套+西装裤），不能是两件外套或两条裤子
                    if require_matching_suit or require_suit_pair:
                        item_name_lower = (item.name or "").lower()
                        item_is_suit_outerwear = "西装外套" in item_name_lower
                        item_is_suit_pants = "西装裤" in item_name_lower
                        item_is_suit = item_is_suit_outerwear or item_is_suit_pants
                        item_color = (item.color or "").lower()
                        
                        # 如果基础是"西装外套"或"西装裤"，搭配的也必须是"西装外套"或"西装裤"，且颜色匹配
                        if base_is_suit:
                            if not item_is_suit:
                                continue  # 跳过非"西装外套"或"西装裤"
                            
                            # 正式风格必须是一套西装（一件外套+一条裤子），不能是两件外套或两条裤子
                            if require_suit_pair:
                                # 必须是一套：如果基础是外套，搭配必须是裤子；如果基础是裤子，搭配必须是外套
                                if base_is_suit_outerwear and not item_is_suit_pants:
                                    continue  # 基础是外套，搭配必须是裤子
                                if base_is_suit_pants and not item_is_suit_outerwear:
                                    continue  # 基础是裤子，搭配必须是外套
                            
                            # 检查颜色是否匹配（允许模糊匹配，如"黑色"和"深黑色"）
                            if base_item_color and item_color:
                                # 颜色匹配检查（支持模糊匹配，加强同色系检查）
                                color_keywords = ["黑", "白", "灰", "蓝", "棕", "深", "浅", "炭", "米", "象牙", "navy", "black", "white", "gray", "grey", "blue", "brown", "dark", "light"]
                                base_keywords = [kw for kw in color_keywords if kw in base_item_color]
                                item_keywords = [kw for kw in color_keywords if kw in item_color]
                                
                                # 如果都有颜色关键词，必须匹配（同色系）
                                if base_keywords and item_keywords:
                                    if not any(kw in base_keywords for kw in item_keywords):
                                        # 如果没有共同的颜色关键词，检查是否都是深色或都是浅色
                                        base_is_dark = any(kw in base_item_color for kw in ["黑", "深", "dark", "navy", "炭黑", "炭"])
                                        item_is_dark = any(kw in item_color for kw in ["黑", "深", "dark", "navy", "炭黑", "炭"])
                                        base_is_light = any(kw in base_item_color for kw in ["白", "浅", "light", "米", "象牙"])
                                        item_is_light = any(kw in item_color for kw in ["白", "浅", "light", "米", "象牙"])
                                        
                                        # 如果都不是深色或都不是浅色，说明颜色不匹配，跳过
                                        if not ((base_is_dark and item_is_dark) or (base_is_light and item_is_light)):
                                            continue  # 颜色不匹配，跳过（必须同色系）
                                # 如果只有一方有颜色关键词，也允许通过（可能是部分未知）
                                elif not base_keywords and not item_keywords:
                                    # 如果两件都没有颜色关键词，允许通过（可能是未知颜色）
                                    pass
                            elif not base_item_color and not item_color:
                                # 如果两件都没有颜色信息，允许通过（可能是未知颜色）
                                pass
                            else:
                                # 如果只有一件有颜色信息，也允许通过（可能是部分未知）
                                pass
                        else:
                            # 如果基础不是"西装外套"或"西装裤"，但要求同色西装，跳过（正式场景只推荐"西装外套"和"西装裤"）
                            continue
                    
                    # 裤子只能搭配外套或上衣
                    if base_type == "裤子":
                        if item_type not in ["外套", "上衣"]:
                            continue
                    elif item_type == "裤子":
                        if base_type not in ["外套", "上衣"]:
                            continue
                    
                    # 检查是否属于组合（但只取2件）
                    item_outfit, item_outfit_clothing = get_outfit_for_clothing(item)
                    if item_outfit and item_outfit_clothing and len(item_outfit_clothing) == 2:
                        # 首先检查组合中是否包含连衣裙，如果包含，直接跳过（连衣裙只能单独推荐）
                        combo_types = [get_clothing_type(combo_item) for combo_item in item_outfit_clothing]
                        if "连衣裙" in combo_types:
                            # 组合中包含连衣裙，跳过此组合（连衣裙只能单独推荐）
                            continue
                        
                        # 规则1：当"活动场景"或"风格"是"运动"时，不能推荐服装名称为"西装外套"和"西装裤"
                        is_sport_occasion = request.occasion == "运动"
                        is_sport_style = request.style == "运动"
                        if is_sport_occasion or is_sport_style:
                            # 检查组合中是否包含"西装外套"或"西装裤"
                            has_suit_item = False
                            for combo_item in item_outfit_clothing:
                                combo_item_name_lower = (combo_item.name or "").lower()
                                if "西装外套" in combo_item_name_lower or "西装裤" in combo_item_name_lower:
                                    has_suit_item = True
                                    break
                            if has_suit_item:
                                # 组合中包含"西装外套"或"西装裤"，跳过此组合
                                continue
                        
                        # 验证组合中的类型不重复，且不能是裤子+裤子，不能是上衣+上衣，不能是外套+外套，且不能包含裙子
                        if len(set(combo_types)) == len(combo_types):
                            # 特别检查：如果组合中包含裙子，跳过（裙子只能单独推荐）
                            if "裙子" in combo_types:
                                continue
                            
                            # 如果基础是连衣裙，不能使用组合（连衣裙只能单独推荐）
                            if base_type == "连衣裙":
                                continue
                            
                            # 特别检查：不能是裤子+裤子
                            combo_pants_count = combo_types.count("裤子")
                            if combo_pants_count > 1:
                                # 跳过：不允许裤子+裤子的组合
                                continue
                            
                            # 特别检查：不能是上衣+上衣
                            combo_top_count = combo_types.count("上衣")
                            if combo_top_count > 1:
                                # 跳过：不允许上衣+上衣的组合
                                continue
                            
                            # 特别检查：不能是外套+外套
                            combo_outerwear_count = combo_types.count("外套")
                            if combo_outerwear_count > 1:
                                # 跳过：不允许外套+外套的组合
                                continue
                            
                            # 检查组合中的第一件是否与基础服装兼容
                            combo_first_type = get_clothing_type(item_outfit_clothing[0])
                            # 如果基础是裤子，组合中的第一件必须是外套或上衣
                            if base_type == "裤子":
                                if combo_first_type not in ["外套", "上衣"]:
                                    continue
                            # 如果组合的第一件是裤子，基础必须是外套或上衣
                            elif combo_first_type == "裤子":
                                if base_type not in ["外套", "上衣"]:
                                    continue
                            
                            if combo_first_type in compatible_types:
                                best_match = item_outfit_clothing[0]
                                best_score = item_score
                                break
                    else:
                        # 确保不是裙子或连衣裙（裙子/连衣裙只能单独推荐）
                        if item_type == "裙子" or item_type == "连衣裙":
                            continue
                        
                        # 如果基础是连衣裙，不能搭配其他服装（连衣裙只能单独推荐）
                        if base_type == "连衣裙":
                            continue
                        
                        # 检查类型兼容性
                        if item_type in compatible_types:
                            # 计算匹配分数
                            match_score = item_score
                            # 如果匹配场景关键词，加分
                            if request.occasion and any(f.startswith("场景:") for f in item_factors):
                                match_score += 0.3
                            # 如果匹配标签，加分
                            if any(f.startswith("标签:") for f in item_factors):
                                match_score += 0.2
                            
                            # 如果要求同色西装，且颜色匹配，大幅加分（优先选择同色系）
                            if require_matching_suit and base_is_suit:
                                item_name_lower = (item.name or "").lower()
                                item_is_suit = "西装外套" in item_name_lower or "西装裤" in item_name_lower
                                if item_is_suit:
                                    item_color = (item.color or "").lower()
                                    if base_item_color and item_color:
                                        # 检查颜色是否匹配
                                        color_keywords = ["黑", "白", "灰", "蓝", "棕", "深", "浅", "black", "white", "gray", "grey", "blue", "brown", "dark", "light", "navy"]
                                        base_keywords = [kw for kw in color_keywords if kw in base_item_color]
                                        item_keywords = [kw for kw in color_keywords if kw in item_color]
                                        
                                        if base_keywords and item_keywords:
                                            if any(kw in base_keywords for kw in item_keywords):
                                                # 有共同的颜色关键词，大幅加分（优先选择）
                                                match_score += 0.5
                                            else:
                                                # 检查是否都是深色或都是浅色
                                                base_is_dark = any(kw in base_item_color for kw in ["黑", "深", "dark", "navy"])
                                                item_is_dark = any(kw in item_color for kw in ["黑", "深", "dark", "navy"])
                                                base_is_light = any(kw in base_item_color for kw in ["白", "浅", "light"])
                                                item_is_light = any(kw in item_color for kw in ["白", "浅", "light"])
                                                
                                                if (base_is_dark and item_is_dark) or (base_is_light and item_is_light):
                                                    # 都是深色或都是浅色，加分（次优先选择）
                                                    match_score += 0.3
                            
                            # 检查：如果基础是裤子，候选不能是裤子（最多只能有一件裤子）
                            if base_type == "裤子" and item_type == "裤子":
                                continue  # 跳过，不能有两件裤子
                            
                            if match_score > best_score:
                                best_match = item
                                best_score = match_score
                
                if best_match:
                    # 最终检查：确保不会导致多件裤子
                    best_match_type = get_clothing_type(best_match)
                    if base_type == "裤子" and best_match_type == "裤子":
                        # 如果基础是裤子，候选不能是裤子
                        best_match = None
                    # 检查：如果搭配方案中已有裤子或上衣，不能添加连衣裙
                    elif best_match_type == "连衣裙":
                        # 检查outfit_items中是否已有裤子或上衣
                        has_pants_or_top = base_type in ["裤子", "上衣"]
                        has_short_sleeve = is_short_sleeve(base_item)
                        if has_pants_or_top or has_short_sleeve:
                            # 如果已有裤子、上衣或短袖，不能添加连衣裙
                            best_match = None
                    # 检查：如果搭配方案中已有连衣裙，不能添加裤子或上衣
                    elif base_type == "连衣裙":
                        # 如果基础是连衣裙，不能添加其他服装
                        best_match = None
                    # 检查：如果搭配方案中已有短袖，不能添加连衣裙
                    elif is_short_sleeve(best_match) and base_type == "连衣裙":
                        # 如果基础是连衣裙，不能添加短袖
                        best_match = None
                    # 检查：如果搭配方案中已有短袖，不能添加连衣裙
                    elif best_match_type == "连衣裙" and is_short_sleeve(base_item):
                        # 如果已有短袖，不能添加连衣裙
                        best_match = None
                    else:
                        outfit_items.append(best_match)
                        used_items.add(best_match.id)
                else:
                    # 如果没有找到，找一个不同类型且兼容的（不能是裙子）
                    for item, item_score, item_factors, item_can_standalone, item_type in filtered_clothing:
                        if (item.id not in used_items and 
                            not item_can_standalone and
                            item_type != base_type and
                            item_type in compatible_types):
                            # 确保不是裙子或连衣裙（裙子/连衣裙只能单独推荐）
                            if item_type == "裙子" or item_type == "连衣裙":
                                continue
                            
                            # 如果基础是连衣裙，不能搭配其他服装（连衣裙只能单独推荐）
                            if base_type == "连衣裙":
                                continue
                            
                            # 规则2：如果要求同色西装，确保搭配的也是同色且名称为"西装外套"或"西装裤"
                            # 正式风格必须是一套西装（西装外套+西装裤），不能是两件外套或两条裤子
                            if require_matching_suit or require_suit_pair:
                                item_name_lower = (item.name or "").lower()
                                item_is_suit_outerwear = "西装外套" in item_name_lower
                                item_is_suit_pants = "西装裤" in item_name_lower
                                item_is_suit = item_is_suit_outerwear or item_is_suit_pants
                                item_color = (item.color or "").lower()
                                
                                # 如果基础是"西装外套"或"西装裤"，搭配的也必须是"西装外套"或"西装裤"，且颜色匹配
                                if base_is_suit:
                                    if not item_is_suit:
                                        continue  # 跳过非"西装外套"或"西装裤"
                                    
                                    # 正式风格必须是一套西装（一件外套+一条裤子），不能是两件外套或两条裤子
                                    if require_suit_pair:
                                        # 必须是一套：如果基础是外套，搭配必须是裤子；如果基础是裤子，搭配必须是外套
                                        if base_is_suit_outerwear and not item_is_suit_pants:
                                            continue  # 基础是外套，搭配必须是裤子
                                        if base_is_suit_pants and not item_is_suit_outerwear:
                                            continue  # 基础是裤子，搭配必须是外套
                                    
                                    # 检查颜色是否匹配
                                    if base_item_color and item_color:
                                        # 颜色匹配检查（支持模糊匹配，加强同色系检查）
                                        color_keywords = ["黑", "白", "灰", "蓝", "棕", "深", "浅", "炭", "米", "象牙", "navy", "black", "white", "gray", "grey", "blue", "brown", "dark", "light"]
                                        base_keywords = [kw for kw in color_keywords if kw in base_item_color]
                                        item_keywords = [kw for kw in color_keywords if kw in item_color]
                                        
                                        # 如果都有颜色关键词，必须匹配（同色系）
                                        if base_keywords and item_keywords:
                                            if not any(kw in base_keywords for kw in item_keywords):
                                                # 如果没有共同的颜色关键词，检查是否都是深色或都是浅色
                                                base_is_dark = any(kw in base_item_color for kw in ["黑", "深", "dark", "navy", "炭黑", "炭"])
                                                item_is_dark = any(kw in item_color for kw in ["黑", "深", "dark", "navy", "炭黑", "炭"])
                                                base_is_light = any(kw in base_item_color for kw in ["白", "浅", "light", "米", "象牙"])
                                                item_is_light = any(kw in item_color for kw in ["白", "浅", "light", "米", "象牙"])
                                                
                                                # 如果都不是深色或都不是浅色，说明颜色不匹配，跳过
                                                if not ((base_is_dark and item_is_dark) or (base_is_light and item_is_light)):
                                                    continue  # 颜色不匹配，跳过（必须同色系）
                                        # 如果只有一方有颜色关键词，也允许通过（可能是部分未知）
                                        elif not base_keywords and not item_keywords:
                                            # 如果两件都没有颜色关键词，允许通过（可能是未知颜色）
                                            pass
                                else:
                                    # 如果基础不是"西装外套"或"西装裤"，但要求同色西装，跳过（正式场景只推荐"西装外套"和"西装裤"）
                                    continue
                            
                            # 再次验证类型规则
                            # 连衣裙只能单独推荐，不能与其他服装搭配
                            if item_type == "连衣裙":
                                continue  # 跳过连衣裙，不能与其他服装搭配
                            if base_type == "连衣裙":
                                continue  # 基础是连衣裙，不能搭配其他服装
                            
                            # 检查：如果搭配方案中已有裤子或上衣，不能添加连衣裙
                            if item_type == "连衣裙" and base_type in ["裤子", "上衣"]:
                                continue  # 如果已有裤子或上衣，不能添加连衣裙
                            
                            # 检查：如果搭配方案中已有短袖，不能添加连衣裙
                            if item_type == "连衣裙" and is_short_sleeve(base_item):
                                continue  # 如果已有短袖，不能添加连衣裙
                            
                            # 检查：如果搭配方案中已有连衣裙，不能添加裤子或上衣
                            if base_type == "连衣裙" and item_type in ["裤子", "上衣"]:
                                continue  # 如果已有连衣裙，不能添加裤子或上衣
                            
                            # 检查：如果搭配方案中已有连衣裙，不能添加短袖
                            if base_type == "连衣裙" and is_short_sleeve(item):
                                continue  # 如果已有连衣裙，不能添加短袖
                            
                            # 检查：最多只能有一件裤子
                            if base_type == "裤子" and item_type == "裤子":
                                continue  # 跳过，不能有两件裤子
                            
                            if base_type == "裤子" and item_type not in ["外套", "上衣"]:
                                continue
                            if item_type == "裤子" and base_type not in ["外套", "上衣"]:
                                continue
                            
                            outfit_items.append(item)
                            used_items.add(item.id)
                            break
                
                # 生成推荐理由
                reason = f"根据{weather_desc}的{occasion_desc}场合，推荐{style_desc}风格的搭配。"
                if len(match_factors) > 0:
                    reason += f"基于{', '.join(match_factors[:2])}匹配，"
                reason += "这套搭配符合穿搭规则的搭配原则。"
            
            # 最终验证：确保符合所有规则
            # 规则1：当"活动场景"或"风格"是"运动"时，不能推荐服装名称为"西装外套"和"西装裤"
            is_sport_occasion = request.occasion == "运动"
            is_sport_style = request.style == "运动"
            if (is_sport_occasion or is_sport_style) and len(outfit_items) > 0:
                for item in outfit_items:
                    item_name_lower = (item.name or "").lower()
                    if "西装外套" in item_name_lower or "西装裤" in item_name_lower:
                        # 包含名称为"西装外套"或"西装裤"的服装，跳过此方案
                        outfit_items = []
                        break
            
            # 规则2：当"风格"是"正式"时，只能推荐"西装外套"或"西装裤"，且必须上装和下装一起搭配出现
            is_formal_style = request.style == "正式"
            if is_formal_style:
                # 如果风格是"正式"，只允许推荐"西装外套"或"西装裤"，且必须2件一起（上装+下装）
                if len(outfit_items) == 1:
                    # 正式风格不允许单独推荐，必须搭配（西装外套+西装裤）
                    outfit_items = []
                elif len(outfit_items) == 2:
                    # 检查两件服装名称是否都是"西装外套"或"西装裤"，且必须同色系
                    item1_name_lower = (outfit_items[0].name or "").lower()
                    item2_name_lower = (outfit_items[1].name or "").lower()
                    
                    item1_is_suit_outerwear = "西装外套" in item1_name_lower
                    item1_is_suit_pants = "西装裤" in item1_name_lower
                    item1_is_suit = item1_is_suit_outerwear or item1_is_suit_pants
                    
                    item2_is_suit_outerwear = "西装外套" in item2_name_lower
                    item2_is_suit_pants = "西装裤" in item2_name_lower
                    item2_is_suit = item2_is_suit_outerwear or item2_is_suit_pants
                    
                    # 正式风格必须是一套西装（西装外套+西装裤），不能是两件外套或两条裤子
                    if not (item1_is_suit_outerwear and item2_is_suit_pants) and not (item1_is_suit_pants and item2_is_suit_outerwear):
                        # 不是一套西装（一件外套+一条裤子），跳过
                        outfit_items = []
                    # 如果是一套西装（外套+裤子），必须检查颜色匹配（同色系）
                    elif item1_is_suit and item2_is_suit:
                        item1_color = (outfit_items[0].color or "").lower()
                        item2_color = (outfit_items[1].color or "").lower()
                        
                        # 必须检查颜色匹配（同色系）
                        if item1_color and item2_color:
                            # 颜色匹配检查（支持模糊匹配，加强同色系检查）
                            color_keywords = ["黑", "白", "灰", "蓝", "棕", "深", "浅", "炭", "米", "象牙", "navy", "black", "white", "gray", "grey", "blue", "brown", "dark", "light"]
                            item1_keywords = [kw for kw in color_keywords if kw in item1_color]
                            item2_keywords = [kw for kw in color_keywords if kw in item2_color]
                            
                            # 如果都有颜色关键词，必须匹配（同色系）
                            if item1_keywords and item2_keywords:
                                if not any(kw in item1_keywords for kw in item2_keywords):
                                    # 如果没有共同的颜色关键词，检查是否都是深色或都是浅色
                                    item1_is_dark = any(kw in item1_color for kw in ["黑", "深", "dark", "navy", "炭黑", "炭"])
                                    item2_is_dark = any(kw in item2_color for kw in ["黑", "深", "dark", "navy", "炭黑", "炭"])
                                    item1_is_light = any(kw in item1_color for kw in ["白", "浅", "light", "米", "象牙"])
                                    item2_is_light = any(kw in item2_color for kw in ["白", "浅", "light", "米", "象牙"])
                                    
                                    # 如果都不是深色或都不是浅色，说明颜色不匹配，跳过
                                    if not ((item1_is_dark and item2_is_dark) or (item1_is_light and item2_is_light)):
                                        # 颜色不匹配，跳过此方案（必须同色系）
                                        outfit_items = []
                            # 如果只有一方有颜色关键词，也允许通过（可能是部分未知）
                            elif not item1_keywords and not item2_keywords:
                                # 如果两件都没有颜色关键词，允许通过（可能是未知颜色）
                                pass
                        elif not item1_color and not item2_color:
                            # 如果两件都没有颜色信息，允许通过（可能是未知颜色）
                            pass
                        else:
                            # 如果只有一件有颜色信息，也允许通过（可能是部分未知）
                            pass
                    # 如果两件不都是"西装外套"或"西装裤"，已经在上面被过滤掉了
            
            # 规则3：当"活动场景"是"工作"或"商务"时，只能推荐同色且名称为"西装外套"和"西装裤"的服装
            is_formal_occasion = request.occasion in ["工作", "商务"]
            if is_formal_occasion and len(outfit_items) == 2:
                # 检查两件服装名称是否都是"西装外套"或"西装裤"，且颜色匹配
                item1_name_lower = (outfit_items[0].name or "").lower()
                item2_name_lower = (outfit_items[1].name or "").lower()
                
                item1_is_suit_outerwear = "西装外套" in item1_name_lower
                item1_is_suit_pants = "西装裤" in item1_name_lower
                item1_is_suit = item1_is_suit_outerwear or item1_is_suit_pants
                
                item2_is_suit_outerwear = "西装外套" in item2_name_lower
                item2_is_suit_pants = "西装裤" in item2_name_lower
                item2_is_suit = item2_is_suit_outerwear or item2_is_suit_pants
                
                # 如果两件都是"西装外套"或"西装裤"，检查颜色是否匹配
                if item1_is_suit and item2_is_suit:
                    item1_color = (outfit_items[0].color or "").lower()
                    item2_color = (outfit_items[1].color or "").lower()
                    
                    if item1_color and item2_color:
                        # 颜色匹配检查（支持模糊匹配，加强同色系检查）
                        color_keywords = ["黑", "白", "灰", "蓝", "棕", "深", "浅", "炭", "米", "象牙", "navy", "black", "white", "gray", "grey", "blue", "brown", "dark", "light"]
                        item1_keywords = [kw for kw in color_keywords if kw in item1_color]
                        item2_keywords = [kw for kw in color_keywords if kw in item2_color]
                        
                        # 如果都有颜色关键词，必须匹配（同色系）
                        if item1_keywords and item2_keywords:
                            if not any(kw in item1_keywords for kw in item2_keywords):
                                # 如果没有共同的颜色关键词，检查是否都是深色或都是浅色
                                item1_is_dark = any(kw in item1_color for kw in ["黑", "深", "dark", "navy", "炭黑", "炭"])
                                item2_is_dark = any(kw in item2_color for kw in ["黑", "深", "dark", "navy", "炭黑", "炭"])
                                item1_is_light = any(kw in item1_color for kw in ["白", "浅", "light", "米", "象牙"])
                                item2_is_light = any(kw in item2_color for kw in ["白", "浅", "light", "米", "象牙"])
                                
                                # 如果都不是深色或都不是浅色，说明颜色不匹配，跳过
                                if not ((item1_is_dark and item2_is_dark) or (item1_is_light and item2_is_light)):
                                    # 颜色不匹配，跳过此方案（必须同色系）
                                    outfit_items = []
                        # 如果只有一方有颜色关键词，也允许通过（可能是部分未知）
                        elif not item1_keywords and not item2_keywords:
                            # 如果两件都没有颜色关键词，允许通过（可能是未知颜色）
                            pass
                else:
                    # 如果两件不都是"西装外套"或"西装裤"，跳过此方案（正式场景只推荐"西装外套"和"西装裤"）
                    # 或者不是一套西装（外套+裤子），跳过
                    outfit_items = []
            
            # 1. 如果只有1件，检查是否符合单独推荐规则
            if len(outfit_items) == 1:
                single_type = get_clothing_type(outfit_items[0])
                
                # 连衣裙只能单独推荐，无论任何条件
                if single_type == "连衣裙":
                    # 连衣裙可以单独推荐，通过验证
                    pass
                else:
                    is_formal_style = request.style == "正式"
                    if is_formal_style:
                        # 正式风格时，不允许单独推荐，必须搭配（西装外套+西装裤）
                        # 跳过单独推荐，必须成对出现
                        continue
                    else:
                        # 非正式风格时，单独推荐必须是裙子（连衣裙已经在上面处理）
                        if single_type == "裤子":
                            # 跳过：裤子不能单独推荐
                            continue
                        # 只有裙子可以单独推荐（连衣裙已经在上面处理）
                        if single_type != "裙子":
                            # 如果不是裙子，跳过
                            continue
            # 2. 如果是2件，必须类型不重复，且不能是裤子+裤子，不能是上衣+上衣，不能是外套+外套，且不能包含裙子或连衣裙
            elif len(outfit_items) == 2:
                # 验证类型不重复
                outfit_types = [get_clothing_type(item) for item in outfit_items]
                # 严格检查：不能有两个相同类型
                if len(set(outfit_types)) != len(outfit_types):
                    # 类型重复，跳过
                    continue
                
                # 特别检查：如果包含裙子或连衣裙，跳过（裙子/连衣裙只能单独推荐）
                if "裙子" in outfit_types or "连衣裙" in outfit_types:
                    continue
                
                # 特别检查：如果搭配方案中有裤子、上衣或短袖，不能有连衣裙
                has_pants = "裤子" in outfit_types
                has_top = "上衣" in outfit_types
                has_dress = "连衣裙" in outfit_types
                # 检查是否有短袖
                has_short_sleeve = any(is_short_sleeve(item) for item in outfit_items)
                if (has_pants or has_top or has_short_sleeve) and has_dress:
                    # 如果已有裤子、上衣或短袖，不能有连衣裙
                    continue
                
                # 特别检查：不能是裤子+裤子
                pants_count = outfit_types.count("裤子")
                if pants_count > 1:
                    # 跳过：不允许裤子+裤子
                    continue
                
                # 特别检查：不能是上衣+上衣
                top_count = outfit_types.count("上衣")
                if top_count > 1:
                    # 跳过：不允许上衣+上衣
                    continue
                
                # 特别检查：不能是外套+外套
                outerwear_count = outfit_types.count("外套")
                if outerwear_count > 1:
                    # 跳过：不允许外套+外套
                    continue
                
                # 正式风格特殊检查：必须是一套西装（西装外套+西装裤）
                is_formal_style = request.style == "正式"
                if is_formal_style:
                    item1_name_lower = (outfit_items[0].name or "").lower()
                    item2_name_lower = (outfit_items[1].name or "").lower()
                    
                    item1_is_suit_outerwear = "西装外套" in item1_name_lower
                    item1_is_suit_pants = "西装裤" in item1_name_lower
                    item2_is_suit_outerwear = "西装外套" in item2_name_lower
                    item2_is_suit_pants = "西装裤" in item2_name_lower
                    
                    # 必须是一套西装（一件外套+一条裤子），不能是两件外套或两条裤子
                    if not (item1_is_suit_outerwear and item2_is_suit_pants) and not (item1_is_suit_pants and item2_is_suit_outerwear):
                        # 不是一套西装（一件外套+一条裤子），跳过
                        continue
                
                # 如果只有1条裤子，另一件必须是外套或上衣
                if pants_count == 1:
                    other_types = [t for t in outfit_types if t != "裤子"]
                    if len(other_types) > 0 and other_types[0] not in ["外套", "上衣"]:
                        # 裤子只能搭配外套或上衣
                        continue
            # 3. 如果件数不符合要求，跳过
            else:
                continue
            
            # 通过所有验证，添加到推荐列表
            # 生成方案签名（用于反馈识别）
            outfit_ids = tuple(sorted([item.id for item in outfit_items]))
            outfit_signature = ",".join(map(str, outfit_ids))
            
            # 检查用户是否不喜欢此方案（不喜欢的直接跳过）
            if outfit_signature in disliked_signatures:
                # 跳过用户不喜欢的方案
                continue
            
            # 如果用户喜欢此方案，提高优先级
            is_liked = outfit_signature in liked_signatures
            feedback_score = outfit_feedback_scores.get(outfit_signature, 0)
            
            if len(outfit_items) == 1:
                # 单独推荐连衣裙或裙子
                if outfit_ids not in seen_outfit_combinations:
                    seen_outfit_combinations.add(outfit_ids)
                    # 如果用户喜欢此方案，提高置信度
                    confidence_boost = 0.1 if is_liked else 0.0
                    confidence_boost += feedback_score * 0.05  # 根据反馈分数调整
                    
                    recommended_outfits.append({
                        "outfit_id": f"outfit_{base_item.id}_{recommended_count}",
                        "items": [
                            {
                                "id": item.id,
                                "type": item.category or "未知",
                                "name": item.name,
                                "color": item.color or "未知",
                                "image_url": item.image_url
                            } for item in outfit_items
                        ],
                        "reason": reason,
                        "confidence": min(0.95, 0.75 + base_score * 0.2 + confidence_boost),
                        "weather_suitability": weather_desc,
                        "style_tags": [request.style] if request.style else ["casual"],
                        "outfit_signature": outfit_signature  # 添加签名用于前端反馈
                    })
                    recommended_count += 1
            elif len(outfit_items) == 2:
                # 去重：检查是否已有相同服装组合的推荐
                if outfit_ids not in seen_outfit_combinations:
                    seen_outfit_combinations.add(outfit_ids)
                    # 如果用户喜欢此方案，提高置信度
                    confidence_boost = 0.1 if is_liked else 0.0
                    confidence_boost += feedback_score * 0.05  # 根据反馈分数调整
                    
                    recommended_outfits.append({
                        "outfit_id": f"outfit_{base_item.id}_{recommended_count}",
                        "items": [
                            {
                                "id": item.id,
                                "type": item.category or "未知",
                                "name": item.name,
                                "color": item.color or "未知",
                                "image_url": item.image_url
                            } for item in outfit_items
                        ],
                        "reason": reason,
                        "confidence": min(0.95, 0.7 + base_score * 0.25 + confidence_boost),
                        "weather_suitability": weather_desc,
                        "style_tags": [request.style] if request.style else ["casual"],
                        "outfit_signature": outfit_signature  # 添加签名用于前端反馈
                    })
                    recommended_count += 1
        
        # 7. 如果没有足够的搭配，从用户衣柜中补充（确保每组2件）
        # 优先使用未推荐过的服装，确保所有服装都有机会被推荐
        # 考虑用户反馈：喜欢的搭配优先推荐
        if len(recommended_outfits) < 5 and user_clothing:
            import random
            # 统计每个服装的推荐次数和反馈（从历史反馈中获取）
            clothing_recommendation_count = {}
            clothing_like_count = {}
            clothing_dislike_count = {}
            
            for feedback in feedback_records:
                # 解析签名中的服装ID
                try:
                    item_ids = [int(id_str) for id_str in feedback.outfit_signature.split(",") if id_str.isdigit()]
                    for item_id in item_ids:
                        clothing_recommendation_count[item_id] = clothing_recommendation_count.get(item_id, 0) + 1
                        if feedback.is_liked:
                            clothing_like_count[item_id] = clothing_like_count.get(item_id, 0) + 1
                        else:
                            clothing_dislike_count[item_id] = clothing_dislike_count.get(item_id, 0) + 1
                except:
                    pass
            
            remaining_items = [item for item in user_clothing if item.id not in used_items]
            if not remaining_items:
                # 如果所有服装都已使用，重置used_items并重新选择
                remaining_items = [item for item in user_clothing]
                used_items.clear()
            
            if remaining_items:
                # 按权重排序，优先推荐权重高的（考虑用户反馈）
                # 权重 = -推荐次数 * 0.1 + 喜欢次数 * 0.3 - 不喜欢次数 * 0.5
                def calculate_item_weight(item):
                    item_id = item.id
                    rec_count = clothing_recommendation_count.get(item_id, 0)
                    like_count = clothing_like_count.get(item_id, 0)
                    dislike_count = clothing_dislike_count.get(item_id, 0)
                    weight = -rec_count * 0.1 + like_count * 0.3 - dislike_count * 0.5
                    return weight
                
                remaining_items.sort(key=calculate_item_weight, reverse=True)
                num_needed = min(5 - len(recommended_outfits), len(remaining_items) // 2)
                for _ in range(num_needed):
                    if len(remaining_items) < 2:
                        break
                    
                    # 优先选择推荐次数最少的服装
                    base_item = remaining_items[0]
                    
                    # 温度低于20度时不推荐短袖
                    if is_short_sleeve(base_item) and temperature < 20:
                        remaining_items.remove(base_item)
                        continue
                    
                    remaining_items.remove(base_item)
                    
                    # 判断基础服装类型
                    base_type = get_clothing_type(base_item)
                    # 只有连衣裙和裙子可以单独推荐，裤子必须搭配
                    can_standalone = (base_type == "连衣裙" or base_type == "裙子") and base_type != "裤子"
                    
                    # 初始化 outfit_items 和 reason
                    outfit_items = []
                    reason = ""
                    
                    if can_standalone:
                        # 连衣裙或裙子单独推荐
                        outfit_items = [base_item]
                        used_items.add(base_item.id)
                        
                        item_type_name = "连衣裙" if base_type == "连衣裙" else "裙子"
                        weather_desc = f"{temperature}°C" if weather_info else "未知温度"
                        reason = f"为您推荐适合{weather_desc}天气的{item_type_name}。{item_type_name}是一件式单品，可单独穿着。"
                    else:
                        # 检查是否属于组合
                        outfit, outfit_clothing = get_outfit_for_clothing(base_item)
                        
                        if outfit and outfit_clothing and len(outfit_clothing) == 2:
                            # 验证组合中的类型不重复，且不能是裤子+裤子，且不能包含裙子
                            outfit_types = [get_clothing_type(item) for item in outfit_clothing]
                            # 严格检查：不能有两个相同类型
                            if len(set(outfit_types)) == len(outfit_types):
                                # 特别检查：如果包含裙子，跳过（裙子只能单独推荐）
                                if "裙子" in outfit_types:
                                    outfit_items = []
                                # 特别检查：不能是裤子+裤子
                                elif outfit_types.count("裤子") > 1:
                                    # 跳过：不允许裤子+裤子的组合
                                    outfit_items = []
                                elif outfit_types.count("裤子") == 1:
                                    # 如果组合中有1条裤子，检查另一件是否允许与裤子搭配
                                    other_type = [t for t in outfit_types if t != "裤子"][0]
                                    if other_type not in ["外套", "上衣"]:
                                        # 裤子只能搭配外套或上衣
                                        outfit_items = []
                                    else:
                                        outfit_items = outfit_clothing
                                        for item in outfit_clothing:
                                            if item in remaining_items:
                                                remaining_items.remove(item)
                                            used_items.add(item.id)
                                        
                                        weather_desc = f"{temperature}°C" if weather_info else "未知温度"
                                        reason = f"为您推荐您的组合「{outfit.name}」，适合{weather_desc}天气。"
                                else:
                                    # 没有裤子，正常处理
                                    outfit_items = outfit_clothing
                                    for item in outfit_clothing:
                                        if item in remaining_items:
                                            remaining_items.remove(item)
                                        used_items.add(item.id)
                                    
                                    weather_desc = f"{temperature}°C" if weather_info else "未知温度"
                                    reason = f"为您推荐您的组合「{outfit.name}」，适合{weather_desc}天气。"
                            else:
                                # 类型重复，清空
                                outfit_items = []
                        
                        if not outfit_items:
                            # 寻找搭配的服装（确保2件且类型不重复）
                            outfit_items = [base_item]
                            used_items.add(base_item.id)
                            
                            # 获取兼容类型
                            compatible_types = get_compatible_category(base_type, base_item.category)
                            
                            # 找一个不同类型且兼容的服装
                            for item in remaining_items:
                                item_type = get_clothing_type(item)
                                
                                # 跳过连衣裙和裙子
                                if item_type in ["连衣裙", "裙子"]:
                                    continue
                                
                                # 温度低于20度时不推荐短袖
                                if is_short_sleeve(item) and temperature < 20:
                                    continue
                                
                                # 确保类型不重复
                                if item_type == base_type:
                                    continue
                                
                                # 检查：如果搭配方案中已有裤子或上衣，不能添加连衣裙
                                if item_type == "连衣裙" and base_type in ["裤子", "上衣"]:
                                    continue  # 如果已有裤子或上衣，不能添加连衣裙
                                
                                # 检查：如果搭配方案中已有短袖，不能添加连衣裙
                                if item_type == "连衣裙" and is_short_sleeve(base_item):
                                    continue  # 如果已有短袖，不能添加连衣裙
                                
                                # 检查：如果搭配方案中已有连衣裙，不能添加裤子或上衣
                                if base_type == "连衣裙" and item_type in ["裤子", "上衣"]:
                                    continue  # 如果已有连衣裙，不能添加裤子或上衣
                                
                                # 检查：如果搭配方案中已有连衣裙，不能添加短袖
                                if base_type == "连衣裙" and is_short_sleeve(item):
                                    continue  # 如果已有连衣裙，不能添加短袖
                                
                                # 检查：最多只能有一件裤子
                                if base_type == "裤子" and item_type == "裤子":
                                    continue  # 跳过，不能有两件裤子
                                
                                # 裤子只能搭配外套或上衣
                                if base_type == "裤子" and item_type not in ["外套", "上衣"]:
                                    continue
                                if item_type == "裤子" and base_type not in ["外套", "上衣"]:
                                    continue
                                
                                # 检查类型兼容性
                                if item_type in compatible_types:
                                    outfit_items.append(item)
                                    used_items.add(item.id)
                                    remaining_items.remove(item)
                                    break
                            
                            if len(outfit_items) < 2:
                                continue
                            
                            weather_desc = f"{temperature}°C" if weather_info else "未知温度"
                            reason = f"为您推荐一套适合{weather_desc}天气的搭配方案。"
                    
                    # 最终验证：确保符合所有规则
                    # 1. 如果只有1件，必须是连衣裙或裙子，不能是裤子
                    if len(outfit_items) == 1:
                        single_type = get_clothing_type(outfit_items[0])
                        if single_type == "裤子":
                            # 跳过：裤子不能单独推荐
                            continue
                        # 只有连衣裙或裙子可以单独推荐
                        if single_type not in ["连衣裙", "裙子"]:
                            # 如果不是连衣裙或裙子，跳过
                            continue
                        # 生成方案签名
                        outfit_ids = tuple(sorted([item.id for item in outfit_items]))
                        outfit_signature = ",".join(map(str, outfit_ids))
                        
                        # 检查用户是否不喜欢此方案（不喜欢的直接跳过）
                        if outfit_signature in disliked_signatures:
                            continue
                        
                        # 如果用户喜欢此方案，提高优先级
                        is_liked = outfit_signature in liked_signatures
                        feedback_score = outfit_feedback_scores.get(outfit_signature, 0)
                        
                        if can_standalone:
                            # 连衣裙或裙子单独推荐
                            # 去重：检查是否已有相同服装组合的推荐
                            if outfit_ids not in seen_outfit_combinations:
                                seen_outfit_combinations.add(outfit_ids)
                                # 如果用户喜欢此方案，提高置信度
                                confidence_boost = 0.1 if is_liked else 0.0
                                confidence_boost += feedback_score * 0.05  # 根据反馈分数调整
                                
                                recommended_outfits.append({
                                    "outfit_id": f"outfit_user_{len(recommended_outfits)}",
                                    "items": [
                                        {
                                            "id": item.id,
                                            "type": item.category or "未知",
                                            "name": item.name,
                                            "color": item.color or "未知",
                                            "image_url": item.image_url
                                        } for item in outfit_items
                                    ],
                                    "reason": reason,
                                    "confidence": min(0.95, 0.7 + confidence_boost),
                                    "weather_suitability": weather_desc,
                                    "style_tags": [request.style] if request.style else ["casual"],
                                    "outfit_signature": outfit_signature
                                })
                    # 2. 如果是2件，必须类型不重复，且不能是裤子+裤子，且不能包含裙子
                    elif len(outfit_items) == 2:
                        # 验证类型不重复
                        outfit_types = [get_clothing_type(item) for item in outfit_items]
                        # 严格检查：不能有两个相同类型
                        if len(set(outfit_types)) != len(outfit_types):
                            # 类型重复，跳过
                            continue
                        
                        # 特别检查：如果包含裙子，跳过（裙子只能单独推荐）
                        if "裙子" in outfit_types:
                            continue
                        
                        # 特别检查：如果包含连衣裙，跳过（连衣裙只能单独推荐）
                        if "连衣裙" in outfit_types:
                            continue
                        
                        # 特别检查：如果搭配方案中有裤子或上衣，不能有连衣裙
                        has_pants = "裤子" in outfit_types
                        has_top = "上衣" in outfit_types
                        has_dress = "连衣裙" in outfit_types
                        # 检查是否有短袖
                        has_short_sleeve = any(is_short_sleeve(item) for item in outfit_items)
                        if (has_pants or has_top or has_short_sleeve) and has_dress:
                            # 如果已有裤子、上衣或短袖，不能有连衣裙
                            continue
                        
                        # 特别检查：不能是裤子+裤子
                        pants_count = outfit_types.count("裤子")
                        if pants_count > 1:
                            # 跳过：不允许裤子+裤子
                            continue
                        elif pants_count == 1:
                            # 如果只有1条裤子，另一件必须是外套或上衣
                            other_types = [t for t in outfit_types if t != "裤子"]
                            if len(other_types) > 0 and other_types[0] not in ["外套", "上衣"]:
                                # 裤子只能搭配外套或上衣
                                continue
                        
                        # 生成方案签名并检查用户反馈
                        outfit_ids = tuple(sorted([item.id for item in outfit_items]))
                        outfit_signature = ",".join(map(str, outfit_ids))
                        
                        # 检查用户是否不喜欢此方案（不喜欢的直接跳过）
                        if outfit_signature in disliked_signatures:
                            continue
                        
                        # 如果用户喜欢此方案，提高优先级
                        is_liked = outfit_signature in liked_signatures
                        feedback_score = outfit_feedback_scores.get(outfit_signature, 0)
                        
                        # 去重：检查是否已有相同服装组合的推荐
                        if outfit_ids not in seen_outfit_combinations:
                            seen_outfit_combinations.add(outfit_ids)
                            # 如果用户喜欢此方案，提高置信度
                            confidence_boost = 0.1 if is_liked else 0.0
                            confidence_boost += feedback_score * 0.05  # 根据反馈分数调整
                            
                            recommended_outfits.append({
                                "outfit_id": f"outfit_user_{len(recommended_outfits)}",
                                "items": [
                                    {
                                        "id": item.id,
                                        "type": item.category or "未知",
                                        "name": item.name,
                                        "color": item.color or "未知",
                                        "image_url": item.image_url
                                    } for item in outfit_items
                                ],
                                "reason": reason,
                                "confidence": min(0.95, 0.7 + confidence_boost),
                                "weather_suitability": weather_desc,
                                "style_tags": [request.style] if request.style else ["casual"],
                                "outfit_signature": outfit_signature
                            })
                    # 3. 如果件数不符合要求，跳过
                    else:
                        continue
        
        # 如果仍然没有推荐，强制从用户衣柜中生成至少1个推荐
        # 使用更智能的fallback策略，确保始终有推荐
        if not recommended_outfits and user_clothing:
            import random
            available_items = [item for item in user_clothing if item.is_active]
            
            # 策略1: 尝试生成多个推荐（最多5个）
            max_fallback_attempts = 50  # 最多尝试50次
            fallback_attempts = 0
            fallback_seen = set()
            
            while len(recommended_outfits) < 5 and fallback_attempts < max_fallback_attempts and len(available_items) > 0:
                fallback_attempts += 1
                
                # 如果有2件或更多服装，尝试生成2件搭配
                if len(available_items) >= 2:
                    # 随机选择2件
                    selected_items = random.sample(available_items, 2)
                    item_types = [get_clothing_type(item) for item in selected_items]
                    
                    # 检查类型不重复
                    if len(set(item_types)) == len(item_types):
                        # 特别检查：如果包含裙子或连衣裙，只保留裙子/连衣裙作为单独推荐
                        if "裙子" in item_types or "连衣裙" in item_types:
                            skirt_item = [item for item in selected_items if get_clothing_type(item) in ["裙子", "连衣裙"]][0]
                            outfit_ids = tuple(sorted([skirt_item.id]))
                            
                            if outfit_ids not in fallback_seen:
                                outfit_signature = ",".join(map(str, outfit_ids))
                                if outfit_signature not in excluded_signatures:
                                    fallback_seen.add(outfit_ids)
                                    recommended_outfits.append({
                                        "outfit_id": f"outfit_fallback_{len(recommended_outfits)}",
                                        "items": [
                                            {
                                                "id": skirt_item.id,
                                                "type": skirt_item.category or "未知",
                                                "name": skirt_item.name,
                                                "color": skirt_item.color or "未知",
                                                "image_url": skirt_item.image_url
                                            }
                                        ],
                                        "reason": f"为您推荐{get_clothing_type(skirt_item)}",
                                        "confidence": 0.6,
                                        "weather_suitability": f"{temperature}°C" if weather_info else "未知温度",
                                        "style_tags": [request.style] if request.style else ["casual"],
                                        "outfit_signature": outfit_signature
                                    })
                                    continue
                        # 验证不是裤子+裤子，且符合搭配规则
                        elif item_types.count("裤子") <= 1:
                            # 检查是否符合搭配规则：裤子只能搭配外套或上衣
                            if item_types.count("裤子") == 1:
                                other_type = [t for t in item_types if t != "裤子"][0]
                                if other_type not in ["外套", "上衣"]:
                                    continue  # 不符合规则，跳过
                            
                            outfit_ids = tuple(sorted([item.id for item in selected_items]))
                            
                            if outfit_ids not in fallback_seen:
                                outfit_signature = ",".join(map(str, outfit_ids))
                                if outfit_signature not in excluded_signatures:
                                    fallback_seen.add(outfit_ids)
                                    recommended_outfits.append({
                                        "outfit_id": f"outfit_fallback_{len(recommended_outfits)}",
                                        "items": [
                                            {
                                                "id": item.id,
                                                "type": item.category or "未知",
                                                "name": item.name,
                                                "color": item.color or "未知",
                                                "image_url": item.image_url
                                            } for item in selected_items
                                        ],
                                        "reason": "为您推荐一套基础搭配方案",
                                        "confidence": 0.6,
                                        "weather_suitability": f"{temperature}°C" if weather_info else "未知温度",
                                        "style_tags": [request.style] if request.style else ["casual"],
                                        "outfit_signature": outfit_signature
                                    })
                                    continue
                
                # 策略2: 如果有连衣裙或裙子，尝试单独推荐
                if len(recommended_outfits) < 5:
                    standalone_items = [item for item in available_items 
                                      if get_clothing_type(item) in ["连衣裙", "裙子"]]
                    for item in standalone_items:
                        if len(recommended_outfits) >= 5:
                            break
                        outfit_ids = tuple(sorted([item.id]))
                        if outfit_ids not in fallback_seen:
                            outfit_signature = ",".join(map(str, outfit_ids))
                            if outfit_signature not in excluded_signatures:
                                fallback_seen.add(outfit_ids)
                                recommended_outfits.append({
                                    "outfit_id": f"outfit_fallback_{len(recommended_outfits)}",
                                    "items": [
                                        {
                                            "id": item.id,
                                            "type": item.category or "未知",
                                            "name": item.name,
                                            "color": item.color or "未知",
                                            "image_url": item.image_url
                                        }
                                    ],
                                    "reason": f"为您推荐{get_clothing_type(item)}",
                                    "confidence": 0.6,
                                    "weather_suitability": f"{temperature}°C" if weather_info else "未知温度",
                                    "style_tags": [request.style] if request.style else ["casual"],
                                    "outfit_signature": outfit_signature
                                })
            
            # 策略3: 如果仍然没有推荐，强制生成至少1个（放宽规则）
            if not recommended_outfits and available_items:
                # 尝试所有可能的组合，直到找到一个有效的
                for attempt in range(min(100, len(available_items) * 10)):
                    if len(available_items) >= 2:
                        selected_items = random.sample(available_items, 2)
                        item_types = [get_clothing_type(item) for item in selected_items]
                        
                        # 放宽规则：只要不是裤子+裤子，且类型不同，就接受
                        if len(set(item_types)) == len(item_types) and item_types.count("裤子") <= 1:
                            outfit_ids = tuple(sorted([item.id for item in selected_items]))
                            outfit_signature = ",".join(map(str, outfit_ids))
                            
                            if outfit_signature not in excluded_signatures:
                                recommended_outfits.append({
                                    "outfit_id": "outfit_fallback_force_0",
                                    "items": [
                                        {
                                            "id": item.id,
                                            "type": item.category or "未知",
                                            "name": item.name,
                                            "color": item.color or "未知",
                                            "image_url": item.image_url
                                        } for item in selected_items
                                    ],
                                    "reason": "为您推荐一套搭配方案",
                                    "confidence": 0.5,
                                    "weather_suitability": f"{temperature}°C" if weather_info else "未知温度",
                                    "style_tags": [request.style] if request.style else ["casual"],
                                    "outfit_signature": outfit_signature
                                })
                                break
                    elif len(available_items) == 1:
                        # 只有1件服装，直接推荐（无论类型）
                        single_item = available_items[0]
                        outfit_ids = tuple(sorted([single_item.id]))
                        outfit_signature = ",".join(map(str, outfit_ids))
                        
                        if outfit_signature not in excluded_signatures:
                            recommended_outfits.append({
                                "outfit_id": "outfit_fallback_force_0",
                                "items": [
                                    {
                                        "id": single_item.id,
                                        "type": single_item.category or "未知",
                                        "name": single_item.name,
                                        "color": single_item.color or "未知",
                                        "image_url": single_item.image_url
                                    }
                                ],
                                "reason": f"为您推荐{single_item.name}",
                                "confidence": 0.5,
                                "weather_suitability": f"{temperature}°C" if weather_info else "未知温度",
                                "style_tags": [request.style] if request.style else ["casual"],
                                "outfit_signature": outfit_signature
                            })
                            break
        
        # 最终检查：确保至少返回1个推荐（如果用户有服装）
        if not recommended_outfits and user_clothing:
            # 最后的fallback：从所有可用服装中随机选择，优先选择不在上一次推荐中的
            import random
            active_items = [item for item in user_clothing if item.is_active]
            if active_items:
                # 尝试找到不在上一次推荐中的服装
                fallback_item = None
                preferred_items = [item for item in active_items 
                                 if get_clothing_type(item) in ["连衣裙", "裙子"]]
                
                # 优先选择不在上一次推荐中的连衣裙或裙子
                if preferred_items:
                    for item in preferred_items:
                        outfit_ids = tuple(sorted([item.id]))
                        outfit_signature = ",".join(map(str, outfit_ids))
                        if outfit_signature not in excluded_signatures:
                            fallback_item = item
                            break
                    # 如果都已被推荐过，随机选择一个
                    if not fallback_item:
                        fallback_item = random.choice(preferred_items)
                else:
                    # 尝试找到不在上一次推荐中的其他服装
                    for item in active_items:
                        outfit_ids = tuple(sorted([item.id]))
                        outfit_signature = ",".join(map(str, outfit_ids))
                        if outfit_signature not in excluded_signatures:
                            fallback_item = item
                            break
                    # 如果都已被推荐过，随机选择一个
                    if not fallback_item:
                        fallback_item = random.choice(active_items)
                
                outfit_ids = tuple(sorted([fallback_item.id]))
                outfit_signature = ",".join(map(str, outfit_ids))
                
                # 如果这个搭配在上一次推荐中，降低置信度
                confidence = 0.4 if outfit_signature in last_recommendation_signatures else 0.5
                
                recommended_outfits.append({
                    "outfit_id": "outfit_fallback_final",
                    "items": [
                        {
                            "id": fallback_item.id,
                            "type": fallback_item.category or "未知",
                            "name": fallback_item.name,
                            "color": fallback_item.color or "未知",
                            "image_url": fallback_item.image_url
                        }
                    ],
                    "reason": f"为您推荐{fallback_item.name}",
                    "confidence": confidence,
                    "weather_suitability": f"{temperature}°C" if weather_info else "未知温度",
                    "style_tags": [request.style] if request.style else ["casual"],
                    "outfit_signature": outfit_signature
                })
        
        neo4j_service.close()
        
        # 更新用户上一次推荐的签名记录
        if recommended_outfits:
            # 记录本次推荐的所有签名
            current_recommendation_signatures = set()
            for outfit in recommended_outfits[:5]:  # 只记录实际返回的推荐
                if "outfit_signature" in outfit:
                    current_recommendation_signatures.add(outfit["outfit_signature"])
            
            # 更新用户的上一次推荐记录
            user_last_recommendations[current_user.id] = current_recommendation_signatures
        
        # 确保至少返回1个推荐（如果用户有服装）
        if recommended_outfits:
            return recommended_outfits[:5]  # 返回前5个推荐
        else:
            # 如果用户没有服装，返回空列表
            return []
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"推荐生成失败: {str(e)}"
        )

@router.post("/feedback")
async def submit_recommendation_feedback(
    feedback: FeedbackRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """提交推荐方案反馈（喜欢/不喜欢）"""
    try:
        # 检查是否已存在反馈
        existing_feedback = db.query(RecommendationFeedback).filter(
            RecommendationFeedback.user_id == current_user.id,
            RecommendationFeedback.outfit_signature == feedback.outfit_signature
        ).first()
        
        if existing_feedback:
            # 更新现有反馈
            existing_feedback.is_liked = feedback.is_liked
            from datetime import datetime
            existing_feedback.updated_at = datetime.now()
        else:
            # 创建新反馈
            new_feedback = RecommendationFeedback(
                user_id=current_user.id,
                outfit_signature=feedback.outfit_signature,
                is_liked=feedback.is_liked
            )
            db.add(new_feedback)
        
        db.commit()
        
        action = "喜欢" if feedback.is_liked else "不喜欢"
        return {
            "message": f"已标记为{action}",
            "outfit_signature": feedback.outfit_signature,
            "is_liked": feedback.is_liked
        }
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"反馈提交失败: {str(e)}"
        )

@router.post("/inspiration/analyze", response_model=Dict)
async def analyze_and_recommend_from_image(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """从上传的图片分析服装并给出推荐"""
    import tempfile
    import os
    
    try:
        # 验证文件类型
        if not file.content_type.startswith('image/'):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="只支持图片文件"
            )
        
        # 初始化服务
        neo4j_service = Neo4jService()
        ml_service = ClothingClassificationService()
        cloudinary_service = CloudinaryService()
        
        # 保存临时文件
        file_ext = '.jpg'
        if file.filename:
            ext = os.path.splitext(file.filename)[1].lower()
            if ext in ['.jpg', '.jpeg', '.png', '.gif', '.webp']:
                file_ext = ext if ext != '.jpeg' else '.jpg'
        
        with tempfile.NamedTemporaryFile(delete=False, suffix=file_ext, mode='wb') as tmp_file:
            content = await file.read()
            tmp_file.write(content)
            tmp_file_path = tmp_file.name
        
        try:
            # 0. 计算图片哈希值，用于识别同一张图片
            import hashlib
            with open(tmp_file_path, 'rb') as f:
                image_hash = hashlib.md5(f.read()).hexdigest()
            
            # 0.5. 检查用户之前是否纠正过这张图片的分类
            user_correction = db.query(ImageClassificationCorrection).filter(
                ImageClassificationCorrection.user_id == current_user.id,
                ImageClassificationCorrection.image_hash == image_hash
            ).first()
            
            # 1. 使用AI模型分析图片（优化：先缩小图片尺寸以加快分析速度）
            analysis_result = ml_service.classify_clothing(tmp_file_path, optimize_speed=True)
            
            # 1.5. 如果用户之前纠正过这张图片，优先使用用户纠正的分类
            if user_correction:
                # 使用用户纠正的分类，但保留其他AI分析结果（颜色、材质等）
                analysis_result["category"] = user_correction.corrected_category
                analysis_result["detailed_category"] = user_correction.corrected_detailed_category or user_correction.corrected_category
                # 提高置信度，因为这是用户确认过的
                if isinstance(analysis_result.get("confidence"), dict):
                    analysis_result["confidence"]["category"] = 0.95
                else:
                    analysis_result["confidence"] = {"category": 0.95, "color": analysis_result.get("confidence", {}).get("color", 0.8) if isinstance(analysis_result.get("confidence"), dict) else 0.8}
            
            # 2. 并行处理：同时进行数据库查询和Cloudinary上传（优化速度）
            import asyncio
            import concurrent.futures
            
            # 创建线程池执行同步操作
            with concurrent.futures.ThreadPoolExecutor(max_workers=2) as executor:
                # 提交任务
                db_future = executor.submit(
                    lambda: db.query(ClothingItem).filter(
                        ClothingItem.owner_id == current_user.id,
                        ClothingItem.is_active == True
                    ).all()
                )
                upload_future = executor.submit(
                    lambda: cloudinary_service.upload_image(tmp_file_path, compress=True)
                )
                
                # 等待两个任务完成
                user_clothing = db_future.result()
                upload_result = upload_future.result()
            
            image_url = upload_result["secure_url"]
            
            # 预加载标签信息（优化：使用批量查询避免N+1问题）
            clothing_tags_map = {}
            if user_clothing:
                clothing_ids = [item.id for item in user_clothing]
                # 一次性查询所有标签
                all_tags = db.query(ClothingTag).filter(
                    ClothingTag.clothing_item_id.in_(clothing_ids)
                ).all()
                # 构建映射
                for tag in all_tags:
                    if tag.clothing_item_id not in clothing_tags_map:
                        clothing_tags_map[tag.clothing_item_id] = {}
                    clothing_tags_map[tag.clothing_item_id][tag.tag_type] = tag.tag_value
            
            # 根据分析结果筛选用户服装
            matching_items = []
            for item in user_clothing:
                score = 0
                item_tags = clothing_tags_map.get(item.id, {})
                
                # 风格匹配（从标签中获取）
                if analysis_result.get("style"):
                    analysis_style = analysis_result["style"].lower()
                    # 检查标签中的风格
                    style_tag = item_tags.get("style", "")
                    if style_tag and analysis_style in style_tag.lower():
                        score += 0.4
                    # 也检查category和subcategory中是否包含风格关键词
                    item_category = (item.category or "").lower()
                    item_subcategory = (item.subcategory or "").lower()
                    item_name = (item.name or "").lower()
                    style_keywords = {
                        "casual": ["casual", "休闲", "日常"],
                        "formal": ["formal", "正式", "正装", "商务"],
                        "sporty": ["sport", "运动", "健身", "athletic"],
                        "romantic": ["romantic", "浪漫", "甜美", "优雅"],
                        "minimalist": ["minimalist", "极简", "简约"],
                        "vintage": ["vintage", "复古", "怀旧"],
                        "classic": ["classic", "经典", "传统"]
                    }
                    keywords = style_keywords.get(analysis_style, [analysis_style])
                    if any(kw in item_category or kw in item_subcategory or kw in item_name for kw in keywords):
                        score += 0.3
                
                # 颜色匹配
                if (analysis_result.get("color") and 
                    item.color and 
                    analysis_result["color"].lower() in item.color.lower()):
                    score += 0.3
                
                # 类型匹配
                if (analysis_result.get("category") and 
                    item.category and 
                    analysis_result["category"].lower() in item.category.lower()):
                    score += 0.3
                
                if score > 0.3:  # 匹配度阈值
                    matching_items.append((item, score))
            
            # 按匹配度排序
            matching_items.sort(key=lambda x: x[1], reverse=True)
            
            # 4. 构建推荐搭配
            recommended_outfits = []
            if matching_items:
                # 选择最佳匹配的服装作为基础
                base_item = matching_items[0][0]
                
                # 获取兼容的服装（从衣柜中找）
                outfit_items = [base_item]
                
                # 根据识别的服装类型和用户衣柜中的服装进行搭配
                base_category = (base_item.category or "").lower()
                analysis_category = (analysis_result.get("category", "") or "").lower()
                # 检查详细分类（可能包含short_sleeve）
                detailed_category = (analysis_result.get("detailed_category", "") or "").lower()
                
                # 判断是否是裙子（包括dress和skirt）
                is_skirt_or_dress = (
                    "dress" in analysis_category or 
                    "skirt" in analysis_category or 
                    "裙子" in analysis_category or
                    "dress" in detailed_category or 
                    "skirt" in detailed_category or
                    "裙子" in detailed_category or
                    "连衣裙" in analysis_category or
                    "连衣裙" in detailed_category
                )
                
                # 获取用户衣柜中的所有服装（用于搭配）
                user_clothing = db.query(ClothingItem).filter(
                    ClothingItem.owner_id == current_user.id,
                    ClothingItem.is_active == True
                ).all()
                
                # 根据识别的服装类型给出相应搭配
                # 规则0: 如果识别出裙子/连衣裙，只推荐鞋子，不推荐上衣和裤子
                if is_skirt_or_dress:
                    # 只找鞋子（优先从匹配的服装中找，如果没有再从所有服装中找）
                    found_shoes = False
                    # 检查是否已经有鞋子
                    has_shoes = any(("shoes" in (item.category or "").lower() or "shoe" in (item.category or "").lower()) for item in outfit_items)
                    
                    if not has_shoes:
                        # 先从匹配的服装中找鞋子
                        for item, score in matching_items[1:]:
                            if item in outfit_items:
                                continue
                            item_cat = (item.category or "").lower()
                            item_name = (item.name or "").lower()
                            # 排除上衣、外套和裤子
                            if ("outerwear" in item_cat or "top" in item_cat or "shirt" in item_cat or "blouse" in item_cat or 
                                "bottom" in item_cat or "pants" in item_cat or "上衣" in item_name or "外套" in item_name or 
                                "裤子" in item_name or "裤" in item_name or "衬衫" in item_name or "T恤" in item_name):
                                continue
                            if ("shoes" in item_cat or "shoe" in item_cat) and item not in outfit_items:
                                outfit_items.append(item)
                                found_shoes = True
                                break
                        
                        # 如果没找到，从所有服装中找鞋子
                        if not found_shoes:
                            for item in user_clothing:
                                if item.id == base_item.id:
                                    continue
                                if item in outfit_items:
                                    continue
                                item_cat = (item.category or "").lower()
                                item_name = (item.name or "").lower()
                                # 排除上衣、外套和裤子
                                if ("outerwear" in item_cat or "top" in item_cat or "shirt" in item_cat or "blouse" in item_cat or 
                                    "bottom" in item_cat or "pants" in item_cat or "上衣" in item_name or "外套" in item_name or 
                                    "裤子" in item_name or "裤" in item_name or "衬衫" in item_name or "T恤" in item_name):
                                    continue
                                if ("shoes" in item_cat or "shoe" in item_cat) and item not in outfit_items:
                                    outfit_items.append(item)
                                    break
                
                # 规则1: 如果识别出外套/上衣，搭配：裤子和鞋子
                elif "outerwear" in analysis_category or "top" in analysis_category or "shirt" in analysis_category or "blouse" in analysis_category:
                    # 先找裤子（优先从匹配的服装中找，如果没有再从所有服装中找）
                    # 确保只找一条裤子，并且检查是否已经有裤子了
                    found_bottom = False
                    # 检查是否已经有裤子
                    has_bottom = any(("bottom" in (item.category or "").lower() or "pants" in (item.category or "").lower()) for item in outfit_items)
                    
                    if not has_bottom:
                        for item, score in matching_items[1:]:
                            item_cat = (item.category or "").lower()
                            if ("bottom" in item_cat or "pants" in item_cat) and item not in outfit_items:
                                outfit_items.append(item)
                                found_bottom = True
                                break
                        
                        if not found_bottom:
                            for item in user_clothing:
                                if item.id == base_item.id:
                                    continue
                                # 确保不会重复添加
                                if item in outfit_items:
                                    continue
                                item_cat = (item.category or "").lower()
                                if ("bottom" in item_cat or "pants" in item_cat):
                                    outfit_items.append(item)
                                    break
                    
                    # 再找鞋子
                    found_shoes = False
                    for item, score in matching_items[1:]:
                        item_cat = (item.category or "").lower()
                        if ("shoes" in item_cat or "shoe" in item_cat) and item not in outfit_items:
                            outfit_items.append(item)
                            found_shoes = True
                            break
                    
                    if not found_shoes:
                        for item in user_clothing:
                            if item.id == base_item.id:
                                continue
                            item_cat = (item.category or "").lower()
                            if ("shoes" in item_cat or "shoe" in item_cat) and item not in outfit_items:
                                outfit_items.append(item)
                                break
                
                # 规则2: 如果识别出裤子，搭配：外套/上衣和鞋子
                elif "bottom" in analysis_category or "pants" in analysis_category:
                    # 先找外套或上衣（优先从匹配的服装中找，如果没有再从所有服装中找）
                    # 确保只找一件外套/上衣，并且检查是否已经有外套/上衣了
                    found_top = False
                    # 检查是否已经有外套/上衣
                    has_top = any(("outerwear" in (item.category or "").lower() or "top" in (item.category or "").lower() or "shirt" in (item.category or "").lower() or "blouse" in (item.category or "").lower()) for item in outfit_items)
                    
                    if not has_top:
                        for item, score in matching_items[1:]:
                            item_cat = (item.category or "").lower()
                            if ("outerwear" in item_cat or "top" in item_cat or "shirt" in item_cat or "blouse" in item_cat) and item not in outfit_items:
                                outfit_items.append(item)
                                found_top = True
                                break
                        
                        if not found_top:
                            for item in user_clothing:
                                if item.id == base_item.id:
                                    continue
                                # 确保不会重复添加
                                if item in outfit_items:
                                    continue
                                item_cat = (item.category or "").lower()
                                if ("outerwear" in item_cat or "top" in item_cat or "shirt" in item_cat or "blouse" in item_cat):
                                    outfit_items.append(item)
                                    break
                    
                    # 再找鞋子
                    found_shoes = False
                    for item, score in matching_items[1:]:
                        item_cat = (item.category or "").lower()
                        if ("shoes" in item_cat or "shoe" in item_cat) and item not in outfit_items:
                            outfit_items.append(item)
                            found_shoes = True
                            break
                    
                    if not found_shoes:
                        for item in user_clothing:
                            if item.id == base_item.id:
                                continue
                            item_cat = (item.category or "").lower()
                            if ("shoes" in item_cat or "shoe" in item_cat) and item not in outfit_items:
                                outfit_items.append(item)
                                break
                
                # 如果识别的是其他类型（如鞋子等），使用原有逻辑
                else:
                    # 如果是上衣，找下装或外套（但如果是裙子，不找裤子）
                    if "top" in base_category or "shirt" in base_category or "blouse" in base_category:
                        for item, score in matching_items[1:]:
                            item_cat = (item.category or "").lower()
                            item_name = (item.name or "").lower()
                            # 如果识别出裙子，排除裤子
                            if is_skirt_or_dress and ("bottom" in item_cat or "pants" in item_cat or "裤子" in item_name or "裤" in item_name):
                                continue
                            if ("bottom" in item_cat or "pants" in item_cat or "outerwear" in item_cat or "jacket" in item_cat) and item not in outfit_items:
                                outfit_items.append(item)
                                if len(outfit_items) >= 2:
                                    break
                    
                    # 如果是下装，找上衣或外套（但如果是裙子，不找裤子）
                    elif "bottom" in base_category or "pants" in base_category:
                        # 如果识别出裙子，不执行此逻辑（裙子不应该和裤子搭配）
                        if not is_skirt_or_dress:
                            for item, score in matching_items[1:]:
                                item_cat = (item.category or "").lower()
                                if ("top" in item_cat or "shirt" in item_cat or "outerwear" in item_cat) and item not in outfit_items:
                                    outfit_items.append(item)
                                    if len(outfit_items) >= 2:
                                        break
                    
                    # 如果是外套，找上衣或下装（但如果是裙子，不找裤子）
                    elif "outerwear" in base_category or "jacket" in base_category:
                        for item, score in matching_items[1:]:
                            item_cat = (item.category or "").lower()
                            item_name = (item.name or "").lower()
                            # 如果识别出裙子，排除裤子
                            if is_skirt_or_dress and ("bottom" in item_cat or "pants" in item_cat or "裤子" in item_name or "裤" in item_name):
                                continue
                            if (("top" in item_cat or "shirt" in item_cat) or ("bottom" in item_cat or "pants" in item_cat)) and item not in outfit_items:
                                outfit_items.append(item)
                                if len(outfit_items) >= 2:
                                    break
                    
                    # 如果不够，添加其他匹配的服装（排除裤子，如果识别出裙子）
                    if len(outfit_items) < 2:
                        for item, score in matching_items[1:]:
                            if item in outfit_items:
                                continue
                            item_cat = (item.category or "").lower()
                            item_name = (item.name or "").lower()
                            # 如果识别出裙子，排除裤子
                            if is_skirt_or_dress and ("bottom" in item_cat or "pants" in item_cat or "裤子" in item_name or "裤" in item_name):
                                continue
                            outfit_items.append(item)
                            if len(outfit_items) >= 2:
                                break
                
                # 生成推荐理由（使用基于规则的算法，不依赖LLM）
                reason = generate_rule_based_recommendation_reason(
                    analysis_result, 
                    outfit_items
                )
                
                recommended_outfits.append({
                    "outfit_id": f"inspiration_{base_item.id}",
                    "items": [
                        {
                            "id": item.id,
                            "type": item.category or "未知",
                            "name": item.name,
                            "color": item.color or "未知",
                            "image_url": item.image_url
                        } for item in outfit_items
                    ],
                    "reason": reason,
                    "confidence": analysis_result.get("confidence", {}).get("category", 0.8) if isinstance(analysis_result.get("confidence"), dict) else 0.8,
                    "weather_suitability": "20-25°C",
                    "style_tags": [analysis_result.get("style", "casual")] if analysis_result.get("style") else ["casual"]
                })
            
            # 5. 如果没有找到匹配的服装，生成通用建议
            if not recommended_outfits:
                general_recommendations = await generate_general_recommendations(analysis_result)
                recommended_outfits.append({
                    "outfit_id": "inspiration_general",
                    "items": general_recommendations["items"],
                    "reason": general_recommendations["reason"],
                    "confidence": 0.7,
                    "weather_suitability": "20-25°C",
                    "style_tags": [analysis_result.get("style", "casual")] if analysis_result.get("style") else ["casual"]
                })
            
            neo4j_service.close()
            
            return {
                "analysis": analysis_result,
                "recommendations": recommended_outfits[:3],  # 返回前3个推荐
                "image_url": image_url,
                "image_hash": image_hash  # 返回图片哈希值，用于保存纠正记录
            }
            
        finally:
            # 清理临时文件
            if os.path.exists(tmp_file_path):
                os.unlink(tmp_file_path)
                
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"分析失败: {str(e)}"
        )

@router.post("/inspiration/correct", status_code=status.HTTP_201_CREATED)
async def save_classification_correction(
    correction: ClassificationCorrectionRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """保存用户对图片分类的纠正记录（用于学习）"""
    try:
        # 检查是否已存在该图片的纠正记录
        existing_correction = db.query(ImageClassificationCorrection).filter(
            ImageClassificationCorrection.user_id == current_user.id,
            ImageClassificationCorrection.image_hash == correction.image_hash
        ).first()
        
        if existing_correction:
            # 更新现有记录
            existing_correction.corrected_category = correction.corrected_category
            existing_correction.corrected_detailed_category = correction.corrected_detailed_category
            if correction.original_category:
                existing_correction.original_category = correction.original_category
            if correction.original_detailed_category:
                existing_correction.original_detailed_category = correction.original_detailed_category
            from datetime import datetime
            existing_correction.updated_at = datetime.now()
        else:
            # 创建新记录
            new_correction = ImageClassificationCorrection(
                user_id=current_user.id,
                image_hash=correction.image_hash,
                corrected_category=correction.corrected_category,
                corrected_detailed_category=correction.corrected_detailed_category,
                original_category=correction.original_category,
                original_detailed_category=correction.original_detailed_category
            )
            db.add(new_correction)
        
        db.commit()
        
        return {
            "message": "分类纠正已保存",
            "image_hash": correction.image_hash,
            "corrected_category": correction.corrected_category
        }
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"保存纠正记录失败: {str(e)}"
        )

@router.post("/inspiration/refresh", response_model=List[RecommendationResponse])
async def refresh_recommendations_from_analysis(
    request: AnalysisBasedRecommendationRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """基于已有分析结果重新生成推荐"""
    try:
        # 初始化服务
        neo4j_service = Neo4jService()
        
        # 构建分析结果字典（模拟从图片分析得到的结果）
        analysis_result = {
            "category": request.category,
            "detailed_category": request.detailed_category or request.category,
            "color": request.color,
            "style": request.style or "casual",
            "material": request.material or "unknown",
            "pattern": request.pattern or "solid",
            "confidence": {"category": 0.8, "color": 0.8, "style": 0.7}
        }
        
        # 获取用户衣柜中的服装
        user_clothing = db.query(ClothingItem).filter(
            ClothingItem.owner_id == current_user.id,
            ClothingItem.is_active == True
        ).all()
        
        if not user_clothing:
            neo4j_service.close()
            return []
        
        # 预加载标签信息
        clothing_tags_map = {}
        for item in user_clothing:
            tags = db.query(ClothingTag).filter(
                ClothingTag.clothing_item_id == item.id
            ).all()
            clothing_tags_map[item.id] = {
                tag.tag_type: tag.tag_value for tag in tags
            }
        
        # 使用与 analyze_and_recommend_from_image 相同的推荐逻辑
        recommended_outfits = []
        analysis_category = (request.detailed_category or request.category).lower()
        
        # 检查是否是裙子或连衣裙
        is_skirt_or_dress = (
            "dress" in analysis_category or 
            "裙子" in analysis_category or 
            "连衣裙" in analysis_category or
            request.detailed_category == "dress"
        )
        
        # 规则0: 如果识别出裙子或连衣裙，只推荐鞋子
        if is_skirt_or_dress:
            # 只搜索鞋子
            matching_items = []
            for item in user_clothing:
                item_cat = (item.category or "").lower()
                item_name = (item.name or "").lower()
                if "shoes" in item_cat or "shoe" in item_cat or "鞋子" in item_name or "鞋" in item_name:
                    score = 0.5  # 基础分数
                    # 颜色匹配
                    if item.color:
                        item_color = item.color.lower()
                        request_color = request.color.lower()
                        if request_color in item_color or item_color in request_color:
                            score += 0.3
                    matching_items.append((item, score))
            
            # 按分数排序
            matching_items.sort(key=lambda x: x[1], reverse=True)
            
            # 添加鞋子到推荐
            if matching_items:
                shoes_item = matching_items[0][0]
                outfit_items = [shoes_item]
                
                reason = generate_rule_based_recommendation_reason(
                    analysis_result,
                    outfit_items
                )
                
                recommended_outfits.append({
                    "outfit_id": f"inspiration_refresh_{shoes_item.id}",
                    "items": [
                        {
                            "id": item.id,
                            "type": item.category or "未知",
                            "name": item.name,
                            "color": item.color or "未知",
                            "image_url": item.image_url
                        } for item in outfit_items
                    ],
                    "reason": reason,
                    "confidence": 0.8,
                    "weather_suitability": "20-25°C",
                    "style_tags": [request.style] if request.style else ["casual"]
                })
        else:
            # 规则1和规则2的逻辑（与 analyze_and_recommend_from_image 相同）
            # 找到最匹配的基础服装
            matching_items = []
            for item in user_clothing:
                item_cat = (item.category or "").lower()
                base_category = analysis_category
                score = 0.0
                
                # 类别匹配
                if base_category in item_cat or item_cat in base_category:
                    score += 0.5
                
                # 颜色匹配
                if item.color:
                    item_color = item.color.lower()
                    request_color = request.color.lower()
                    if request_color in item_color or item_color in request_color:
                        score += 0.3
                
                # 风格匹配
                if request.style and clothing_tags_map.get(item.id, {}).get("style"):
                    tag_style = clothing_tags_map[item.id]["style"].lower()
                    if request.style.lower() in tag_style or tag_style in request.style.lower():
                        score += 0.2
                
                matching_items.append((item, score))
            
            # 按分数排序
            matching_items.sort(key=lambda x: x[1], reverse=True)
            
            if matching_items:
                base_item = matching_items[0][0]
                outfit_items = [base_item]
                base_category = (base_item.category or "").lower()
                
                # 规则1: 如果识别出外套/上衣，搭配：裤子和鞋子
                if "outerwear" in analysis_category or "top" in analysis_category or "shirt" in analysis_category or "blouse" in analysis_category:
                    # 找裤子
                    found_bottom = False
                    has_bottom = any(("bottom" in (item.category or "").lower() or "pants" in (item.category or "").lower()) for item in outfit_items)
                    
                    if not has_bottom:
                        for item, score in matching_items[1:]:
                            item_cat = (item.category or "").lower()
                            if ("bottom" in item_cat or "pants" in item_cat) and item not in outfit_items:
                                outfit_items.append(item)
                                found_bottom = True
                                break
                        
                        if not found_bottom:
                            for item in user_clothing:
                                if item.id == base_item.id:
                                    continue
                                if item in outfit_items:
                                    continue
                                item_cat = (item.category or "").lower()
                                if ("bottom" in item_cat or "pants" in item_cat):
                                    outfit_items.append(item)
                                    break
                    
                    # 找鞋子
                    found_shoes = False
                    for item, score in matching_items[1:]:
                        item_cat = (item.category or "").lower()
                        if ("shoes" in item_cat or "shoe" in item_cat) and item not in outfit_items:
                            outfit_items.append(item)
                            found_shoes = True
                            break
                    
                    if not found_shoes:
                        for item in user_clothing:
                            if item.id == base_item.id:
                                continue
                            item_cat = (item.category or "").lower()
                            if ("shoes" in item_cat or "shoe" in item_cat):
                                outfit_items.append(item)
                                break
                
                # 规则2: 如果识别出裤子，搭配：外套/上衣和鞋子
                elif "bottom" in analysis_category or "pants" in analysis_category:
                    # 找外套或上衣
                    found_top = False
                    has_top = any(("outerwear" in (item.category or "").lower() or "top" in (item.category or "").lower() or "shirt" in (item.category or "").lower() or "blouse" in (item.category or "").lower()) for item in outfit_items)
                    
                    if not has_top:
                        for item, score in matching_items[1:]:
                            item_cat = (item.category or "").lower()
                            if ("outerwear" in item_cat or "top" in item_cat or "shirt" in item_cat or "blouse" in item_cat) and item not in outfit_items:
                                outfit_items.append(item)
                                found_top = True
                                break
                        
                        if not found_top:
                            for item in user_clothing:
                                if item.id == base_item.id:
                                    continue
                                if item in outfit_items:
                                    continue
                                item_cat = (item.category or "").lower()
                                if ("outerwear" in item_cat or "top" in item_cat or "shirt" in item_cat or "blouse" in item_cat):
                                    outfit_items.append(item)
                                    break
                    
                    # 找鞋子
                    found_shoes = False
                    for item, score in matching_items[1:]:
                        item_cat = (item.category or "").lower()
                        if ("shoes" in item_cat or "shoe" in item_cat) and item not in outfit_items:
                            outfit_items.append(item)
                            found_shoes = True
                            break
                    
                    if not found_shoes:
                        for item in user_clothing:
                            if item.id == base_item.id:
                                continue
                            item_cat = (item.category or "").lower()
                            if ("shoes" in item_cat or "shoe" in item_cat):
                                outfit_items.append(item)
                                break
                
                # 生成推荐理由
                reason = generate_rule_based_recommendation_reason(
                    analysis_result,
                    outfit_items
                )
                
                recommended_outfits.append({
                    "outfit_id": f"inspiration_refresh_{base_item.id}",
                    "items": [
                        {
                            "id": item.id,
                            "type": item.category or "未知",
                            "name": item.name,
                            "color": item.color or "未知",
                            "image_url": item.image_url
                        } for item in outfit_items
                    ],
                    "reason": reason,
                    "confidence": 0.8,
                    "weather_suitability": "20-25°C",
                    "style_tags": [request.style] if request.style else ["casual"]
                })
        
        # 如果没有找到匹配的服装，生成通用建议
        if not recommended_outfits:
            general_recommendations = await generate_general_recommendations(analysis_result)
            recommended_outfits.append({
                "outfit_id": "inspiration_refresh_general",
                "items": general_recommendations["items"],
                "reason": general_recommendations["reason"],
                "confidence": 0.7,
                "weather_suitability": "20-25°C",
                "style_tags": [request.style] if request.style else ["casual"]
            })
        
        neo4j_service.close()
        return recommended_outfits[:3]  # 返回前3个推荐
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"刷新推荐失败: {str(e)}"
        )

@router.post("/inspiration", response_model=List[RecommendationResponse])
async def get_inspiration_recommendations(
    request: InspirationRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """穿搭灵感API（使用图片URL）"""
    try:
        # 初始化服务
        neo4j_service = Neo4jService()
        ml_service = ClothingClassificationService()
        
        # 1. 使用深度学习模型分析上传的图片（需要下载图片到本地）
        import tempfile
        import os
        import httpx
        
        # 下载图片到临时文件
        async with httpx.AsyncClient() as client:
            response = await client.get(request.image_url)
            response.raise_for_status()
            
            file_ext = '.jpg'
            if request.image_url.lower().endswith(('.png', '.gif', '.webp')):
                file_ext = os.path.splitext(request.image_url)[1].lower()
            
            with tempfile.NamedTemporaryFile(delete=False, suffix=file_ext, mode='wb') as tmp_file:
                tmp_file.write(response.content)
                tmp_file_path = tmp_file.name
        
        try:
            analysis_result = ml_service.classify_clothing(tmp_file_path)
        finally:
            if os.path.exists(tmp_file_path):
                os.unlink(tmp_file_path)
        
        # 2. 根据分析结果从知识图谱获取相关推荐
        recommendations = []
        
        # 根据识别的风格获取推荐
        if analysis_result.get("style"):
            style_recommendations = neo4j_service.get_style_recommendations(analysis_result["style"])
            recommendations.extend(style_recommendations)
        
        # 根据识别的颜色获取搭配建议
        if analysis_result.get("color"):
            color_combinations = neo4j_service.get_color_combinations(analysis_result["color"])
            recommendations.extend(color_combinations)
        
        # 根据识别的服装类型获取兼容搭配
        if analysis_result.get("category"):
            compatible_items = neo4j_service.get_compatible_items(analysis_result["category"])
            recommendations.extend(compatible_items)
        
        # 3. 从用户衣柜中筛选匹配的服装
        user_clothing = db.query(ClothingItem).filter(
            ClothingItem.owner_id == current_user.id,
            ClothingItem.is_active == True
        ).all()
        
        # 预加载标签信息
        clothing_tags_map = {}
        for item in user_clothing:
            tags = db.query(ClothingTag).filter(
                ClothingTag.clothing_item_id == item.id
            ).all()
            clothing_tags_map[item.id] = {
                tag.tag_type: tag.tag_value for tag in tags
            }
        
        # 根据分析结果筛选用户服装
        matching_items = []
        for item in user_clothing:
            score = 0
            item_tags = clothing_tags_map.get(item.id, {})
            
            # 风格匹配（从标签中获取）
            if analysis_result.get("style"):
                analysis_style = analysis_result["style"].lower()
                # 检查标签中的风格
                style_tag = item_tags.get("style", "")
                if style_tag and analysis_style in style_tag.lower():
                    score += 0.4
                # 也检查category和subcategory中是否包含风格关键词
                item_category = (item.category or "").lower()
                item_subcategory = (item.subcategory or "").lower()
                item_name = (item.name or "").lower()
                style_keywords = {
                    "casual": ["casual", "休闲", "日常"],
                    "formal": ["formal", "正式", "正装", "商务"],
                    "sporty": ["sport", "运动", "健身", "athletic"],
                    "romantic": ["romantic", "浪漫", "甜美", "优雅"],
                    "minimalist": ["minimalist", "极简", "简约"],
                    "vintage": ["vintage", "复古", "怀旧"],
                    "classic": ["classic", "经典", "传统"]
                }
                keywords = style_keywords.get(analysis_style, [analysis_style])
                if any(kw in item_category or kw in item_subcategory or kw in item_name for kw in keywords):
                    score += 0.3
            
            # 颜色匹配
            if (analysis_result.get("color") and 
                item.color and 
                analysis_result["color"].lower() in item.color.lower()):
                score += 0.3
            
            # 类型匹配
            if (analysis_result.get("category") and 
                item.category and 
                analysis_result["category"].lower() in item.category.lower()):
                score += 0.3
            
            if score > 0.3:  # 匹配度阈值
                matching_items.append((item, score))
        
        # 按匹配度排序
        matching_items.sort(key=lambda x: x[1], reverse=True)
        
        # 4. 构建推荐搭配
        recommended_outfits = []
        if matching_items:
            # 选择最佳匹配的服装作为基础
            base_item = matching_items[0][0]
            
            # 获取兼容的服装
            compatible_items = neo4j_service.get_compatible_items(str(base_item.id))
            
            # 构建搭配
            outfit_items = [base_item]
            for comp in compatible_items[:3]:
                comp_id = comp.get("c2", {}).get("id")
                if comp_id:
                    comp_item = next((item for item in user_clothing if item.id == int(comp_id)), None)
                    if comp_item and comp_item not in outfit_items:
                        outfit_items.append(comp_item)
                        if len(outfit_items) >= 3:
                            break
            
            # 如果不够，添加其他匹配的服装
            if len(outfit_items) < 3:
                for item, score in matching_items[1:]:
                    if item not in outfit_items:
                        outfit_items.append(item)
                        if len(outfit_items) >= 3:
                            break
            
            # 生成推荐理由（使用基于规则的算法，不依赖LLM）
            reason = generate_rule_based_recommendation_reason(
                analysis_result, 
                outfit_items
            )
            
            recommended_outfits.append({
                "outfit_id": f"inspiration_{base_item.id}_{len(recommended_outfits)}",
                "items": [
                    {
                        "id": item.id,
                        "type": item.category,
                        "name": item.name,
                        "color": item.color,
                        "image_url": item.image_url
                    } for item in outfit_items
                ],
                "reason": reason,
                "confidence": analysis_result.get("confidence", {}).get("category", 0.8),
                "weather_suitability": "20-25°C",
                "style_tags": [analysis_result.get("style", "casual")]
            })
        
        # 5. 如果没有找到匹配的服装，生成通用建议
        if not recommended_outfits:
            # 基于分析结果生成通用搭配建议
            general_recommendations = await generate_general_recommendations(analysis_result)
            recommended_outfits.append({
                "outfit_id": "inspiration_general",
                "items": general_recommendations["items"],
                "reason": general_recommendations["reason"],
                "confidence": 0.7,
                "weather_suitability": "20-25°C",
                "style_tags": [analysis_result.get("style", "casual")]
            })
        
        neo4j_service.close()
        return recommended_outfits[:3]  # 返回前3个推荐
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"穿搭灵感生成失败: {str(e)}"
        )

def generate_inspiration_reason(analysis_result: Dict, outfit_items: List, description: str = None) -> str:
    """生成穿搭灵感推荐理由"""
    reasons = []
    
    # 基于分析结果
    if analysis_result.get("style"):
        reasons.append(f"基于{analysis_result['style']}风格")
    
    if analysis_result.get("color"):
        reasons.append(f"主色调为{analysis_result['color']}")
    
    if analysis_result.get("category"):
        reasons.append(f"识别为{analysis_result['category']}类型")
    
    # 基于搭配
    if len(outfit_items) >= 2:
        reasons.append("多件单品协调搭配")
    
    # 基于用户描述
    if description:
        reasons.append(f"结合您的描述：{description}")
    
    if not reasons:
        reasons.append("基于图片分析推荐")
    
    return "；".join(reasons)

def generate_rule_based_recommendation_reason(analysis_result: Dict, outfit_items: List) -> str:
    """
    基于规则的推荐理由生成（不依赖LLM）
    
    Args:
        analysis_result: 图片分析结果
        outfit_items: 推荐搭配的服装列表（可以是 ClothingItem 对象或字典）
        
    Returns:
        str: 推荐理由
    """
    # 使用统一的映射函数
    category_cn = classify_category_cn(analysis_result.get('category', ''))
    color_cn = classify_color_cn(analysis_result.get('color', ''))
    
    style_cn = {
        "casual": "休闲",
        "formal": "正式",
        "sporty": "运动",
        "romantic": "浪漫",
        "minimalist": "极简",
        "vintage": "复古",
        "classic": "经典"
    }.get(analysis_result.get('style', ''), analysis_result.get('style', '休闲'))
    
    # 丰富的推荐搭配选项库（颜色+类型自由组合）
    recommendation_items = {
        "上装": [
            "白色T恤", "黑色T恤", "灰色T恤", "蓝色T恤", "红色T恤", "黄色T恤", "绿色T恤", "粉色T恤",
            "白色衬衫", "蓝色衬衫", "条纹衬衫", "格子衬衫", "粉色衬衫", "米色衬衫",
            "灰色卫衣", "黑色卫衣", "白色卫衣", "蓝色卫衣", "红色卫衣",
            "绿色针织衫", "黄色毛衣", "棕色毛衣", "米色毛衣", "卡其色毛衣",
            "红色POLO衫", "蓝色POLO衫", "白色POLO衫", "黑色POLO衫",
            "粉色吊带", "白色吊带", "黑色吊带", "印花衬衫", "碎花衬衫"
        ],
        "下装": [
            "蓝色牛仔裤", "黑色牛仔裤", "白色牛仔裤", "深蓝色牛仔裤", "浅蓝色牛仔裤",
            "黑色裤子", "灰色裤子", "白色裤子", "卡其色长裤", "米色长裤",
            "白色短裤", "黑色短裤", "卡其色短裤", "蓝色短裤",
            "灰色运动裤", "黑色运动裤", "白色运动裤",
            "棕色工装裤", "军绿色工装裤", "黑色工装裤",
            "黑色西裤", "灰色西裤", "深蓝色西裤"
        ],
        "连衣裙 & 连体装": [
            "黑色连衣裙", "白色连衣裙", "红色连衣裙", "蓝色连衣裙", "黄色连衣裙",
            "粉色连衣裙", "绿色连衣裙", "紫色连衣裙", "米色连衣裙",
            "碎花连衣裙", "红色礼服裙", "白色礼服裙", "黑色礼服裙",
            "牛仔背带裤", "黑色背带裤", "绿色连体裤", "白色连体裤"
        ],
        "外套": [
            "卡其色风衣", "黑色风衣", "米色风衣", "深蓝色风衣",
            "黑色西装外套", "深蓝色西装外套", "灰色西装外套",
            "蓝色牛仔夹克", "黑色牛仔夹克", "白色牛仔夹克",
            "米色针织开衫", "灰色针织开衫", "棕色针织开衫",
            "军绿色工装外套", "黑色工装外套", "卡其色工装外套",
            "棕色皮夹克", "黑色皮夹克", "红色夹克", "黄色夹克"
        ],
        "鞋履": [
            "白色运动鞋", "黑色运动鞋", "灰色运动鞋", "蓝色运动鞋", "红色运动鞋",
            "黑色皮鞋", "棕色皮鞋", "深棕色皮鞋", "黑色牛津鞋",
            "棕色马丁靴", "黑色马丁靴", "深棕色马丁靴",
            "米色帆布鞋", "白色帆布鞋", "黑色帆布鞋", "彩色帆布鞋",
            "银色高跟鞋", "黑色高跟鞋", "米色高跟鞋", "红色高跟鞋",
            "白色板鞋", "黑色板鞋", "灰色板鞋",
            "棕色短靴", "黑色短靴", "米色短靴"
        ]
    }
    
    # 根据分析结果选择合适的搭配
    selected_items = []
    
    # 首先尝试从用户衣柜中的实际服装构建描述
    user_item_descriptions = []
    for item in outfit_items[:2]:
        # 处理 ClothingItem 对象或字典
        if hasattr(item, 'color'):
            item_color = item.color or ""
            item_category = item.category or ""
            item_name = item.name or ""
        elif isinstance(item, dict):
            item_color = item.get('color', '')
            item_category = item.get('category', '')
            item_name = item.get('name', '')
        else:
            continue
        
        # 构建描述（先检查类别，如果与识别出的类别相同则跳过）
        item_cat = classify_category_cn(item_category or "")
        
        # 如果这个服装的类别与识别出的类别相同，跳过它
        if category_cn and category_cn != '未知' and item_cat:
            # 检查类别映射关系
            category_mapping = {
                "上衣": ["上装"],
                "外套": ["外套"],
                "裤子": ["裤子", "下装"],
                "下装": ["裤子", "下装"],
                "连衣裙": ["连衣裙", "裙子"],
                "裙子": ["连衣裙", "裙子"],
                "鞋子": ["鞋子", "鞋履"]
            }
            should_skip = False
            if category_cn == item_cat:
                should_skip = True
            elif category_cn in category_mapping:
                if item_cat in category_mapping[category_cn]:
                    should_skip = True
            elif item_cat in category_mapping:
                if category_cn in category_mapping[item_cat]:
                    should_skip = True
            
            if should_skip:
                continue  # 跳过这个服装
        
        # 构建描述
        desc_parts = []
        if item_color:
            color_cn_item = classify_color_cn(item_color)
            if color_cn_item and color_cn_item != '未知':
                desc_parts.append(color_cn_item)
        if item_category:
            category_cn_item = classify_category_cn(item_category)
            if category_cn_item and category_cn_item != '未知':
                desc_parts.append(category_cn_item)
        if item_name and not desc_parts:
            desc_parts.append(item_name)
        
        if desc_parts:
            user_item_descriptions.append(''.join(desc_parts))
        elif item_name:
            user_item_descriptions.append(item_name)
    
    # 优先使用用户衣柜中的服装，然后从推荐库中补充
    import random
    
    # 分析用户衣柜中已有的类别
    user_categories = set()
    for item in outfit_items[:2]:
        if hasattr(item, 'category'):
            cat = classify_category_cn(item.category or "")
            if cat and cat != '未知':
                user_categories.add(cat)
        elif isinstance(item, dict):
            cat = classify_category_cn(item.get('category', ''))
            if cat and cat != '未知':
                user_categories.add(cat)
    
    # 确定需要排除的类别（识别出的类别 + 用户衣柜中已有的类别）
    excluded_categories = set()
    if category_cn and category_cn != '未知':
        excluded_categories.add(category_cn)
    excluded_categories.update(user_categories)
    
    # 辅助函数：判断推荐项属于哪个类别
    def get_item_category(item_name: str) -> str:
        """判断推荐项属于哪个类别"""
        if any(keyword in item_name for keyword in ["T恤", "衬衫", "卫衣", "针织衫", "POLO", "吊带", "毛衣"]):
            return "上装"
        elif any(keyword in item_name for keyword in ["裤", "短裤", "长裤", "运动裤", "工装裤"]):
            return "裤子"
        elif any(keyword in item_name for keyword in ["连衣裙", "连体", "礼服"]):
            return "连衣裙"
        elif any(keyword in item_name for keyword in ["外套", "风衣", "夹克", "开衫"]):
            return "外套"
        elif "鞋" in item_name:
            return "鞋子"
        return "未知"
    
    # 辅助函数：判断某个类别是否应该被排除
    def should_exclude_category(category: str) -> bool:
        """判断某个类别是否应该被排除（与识别出的类别或用户衣柜中的类别相同）"""
        if not category or category == '未知':
            return False
        # 映射关系
        category_mapping = {
            "上衣": ["上装"],
            "外套": ["外套"],
            "裤子": ["裤子", "下装"],
            "下装": ["裤子", "下装"],
            "连衣裙": ["连衣裙", "裙子"],
            "裙子": ["连衣裙", "裙子"],
            "鞋子": ["鞋子", "鞋履"],
            "配饰": ["配饰"]
        }
        # 检查是否与排除列表中的类别匹配
        for excluded in excluded_categories:
            if excluded == category:
                return True
            # 检查映射关系
            if excluded in category_mapping:
                if category in category_mapping[excluded]:
                    return True
            if category in category_mapping:
                if excluded in category_mapping[category]:
                    return True
        return False
    
    # 特殊处理：如果识别出裙子，只推荐鞋子，不推荐上衣和裤子
    is_skirt_or_dress = (
        category_cn in ["裙子", "连衣裙"] or
        any(cat in ["裙子", "连衣裙"] for cat in user_categories) or
        "dress" in (analysis_result.get('category', '') or '').lower() or
        "skirt" in (analysis_result.get('category', '') or '').lower() or
        "裙子" in (analysis_result.get('category', '') or '') or
        "连衣裙" in (analysis_result.get('category', '') or '')
    )
    
    # 如果用户衣柜中有服装，先使用它们（但排除与识别出的类别相同的项）
    if user_item_descriptions:
        # 过滤用户衣柜中的服装，排除与识别出的类别相同的项
        filtered_user_items = []
        for item_desc in user_item_descriptions:
            item_cat = get_item_category(item_desc)
            # 如果识别出裙子，只保留鞋子，排除上衣和裤子
            if is_skirt_or_dress:
                if item_cat == "鞋子":
                    filtered_user_items.append(item_desc)
            elif not should_exclude_category(item_cat):
                filtered_user_items.append(item_desc)
        selected_items = filtered_user_items.copy()
    else:
        selected_items = []
    
    # 辅助函数：过滤推荐项，排除同类型
    def filter_items_by_category(items: List[str], category_key: str) -> List[str]:
        """过滤推荐项，排除与已识别类别相同的项"""
        filtered = []
        for item in items:
            item_cat = get_item_category(item)
            # 如果识别出裙子，只保留鞋子
            if is_skirt_or_dress:
                if item_cat == "鞋子":
                    filtered.append(item)
            elif not should_exclude_category(item_cat):
                filtered.append(item)
        return filtered if filtered else items  # 如果全部被过滤，返回原列表
    
    # 根据分析结果和已有类别，从推荐库中补充搭配
    # 确保推荐搭配包含多个类别（上装、下装、外套、鞋履等），但不包含已识别的类别
    
    # 如果识别出裙子，只推荐鞋子
    if is_skirt_or_dress:
        if not any("鞋" in item for item in selected_items):
            if "鞋履" in recommendation_items:
                filtered_shoes = filter_items_by_category(recommendation_items["鞋履"], "鞋履")
                if filtered_shoes:
                    # 随机选择1-2双鞋子
                    num_shoes = min(2, len(filtered_shoes))
                    selected_items.extend(random.sample(filtered_shoes, num_shoes))
    # 如果识别出上衣或外套，补充下装和鞋履（不补充上装）
    elif category_cn in ["上衣", "外套"] or any(cat in ["上衣", "外套"] for cat in user_categories):
        if not any("裤" in item or "短裤" in item or "长裤" in item or "运动裤" in item or "工装裤" in item for item in selected_items):
            if "下装" in recommendation_items:
                filtered_bottoms = filter_items_by_category(recommendation_items["下装"], "下装")
                if filtered_bottoms:
                    selected_items.append(random.choice(filtered_bottoms))
        if not any("鞋" in item for item in selected_items):
            if "鞋履" in recommendation_items:
                filtered_shoes = filter_items_by_category(recommendation_items["鞋履"], "鞋履")
                if filtered_shoes:
                    selected_items.append(random.choice(filtered_shoes))
        # 不补充上装（因为已经识别出上衣或外套）
    # 如果识别出裤子，补充上装和鞋履（不补充下装）
    elif category_cn in ["裤子", "下装"] or any(cat in ["裤子", "下装"] for cat in user_categories):
        if not any("T恤" in item or "衬衫" in item or "卫衣" in item or "针织衫" in item or "POLO" in item or "吊带" in item or "毛衣" in item for item in selected_items):
            if "上装" in recommendation_items:
                filtered_tops = filter_items_by_category(recommendation_items["上装"], "上装")
                if filtered_tops:
                    selected_items.append(random.choice(filtered_tops))
        if not any("鞋" in item for item in selected_items):
            if "鞋履" in recommendation_items:
                filtered_shoes = filter_items_by_category(recommendation_items["鞋履"], "鞋履")
                if filtered_shoes:
                    selected_items.append(random.choice(filtered_shoes))
        # 不补充下装（因为已经识别出裤子）
    # 如果识别出连衣裙，只推荐鞋子（不推荐外套和上衣）
    # 注意：这个分支已经被上面的 is_skirt_or_dress 处理了，这里保留是为了兼容性，但不会执行
    elif category_cn in ["连衣裙", "裙子"] or any(cat in ["连衣裙", "裙子"] for cat in user_categories):
        # 只推荐鞋子，不推荐其他
        if not any("鞋" in item for item in selected_items):
            if "鞋履" in recommendation_items:
                filtered_shoes = filter_items_by_category(recommendation_items["鞋履"], "鞋履")
                if filtered_shoes:
                    selected_items.append(random.choice(filtered_shoes))
    else:
        # 默认推荐：上装、下装、鞋履（排除已识别的类别）
        if not any("T恤" in item or "衬衫" in item or "卫衣" in item or "针织衫" in item or "POLO" in item or "吊带" in item or "毛衣" in item for item in selected_items):
            if "上装" in recommendation_items:
                filtered_tops = filter_items_by_category(recommendation_items["上装"], "上装")
                if filtered_tops:
                    selected_items.append(random.choice(filtered_tops))
        if not any("裤" in item or "短裤" in item or "长裤" in item or "运动裤" in item or "工装裤" in item for item in selected_items):
            if "下装" in recommendation_items:
                filtered_bottoms = filter_items_by_category(recommendation_items["下装"], "下装")
                if filtered_bottoms:
                    selected_items.append(random.choice(filtered_bottoms))
        if not any("鞋" in item for item in selected_items):
            if "鞋履" in recommendation_items:
                filtered_shoes = filter_items_by_category(recommendation_items["鞋履"], "鞋履")
                if filtered_shoes:
                    selected_items.append(random.choice(filtered_shoes))
    
    # 根据风格调整选择（可选：添加外套，但排除已识别的类别）
    # 但如果识别出裙子，不添加外套
    if not is_skirt_or_dress and style_cn in ["正式", "经典"] and len(selected_items) < 4:
        if not any("外套" in item or "风衣" in item or "夹克" in item or "开衫" in item for item in selected_items):
            if "外套" in recommendation_items:
                filtered_outerwear = filter_items_by_category(recommendation_items["外套"], "外套")
                if filtered_outerwear:
                    selected_items.append(random.choice(filtered_outerwear))
    
    # 确保推荐搭配至少包含3项，最多5项，让推荐更丰富
    # 但如果识别出裙子，只推荐鞋子，不需要补充其他类别
    if not is_skirt_or_dress:
        while len(selected_items) < 3:
            # 随机选择一个类别补充（排除已识别的类别）
            available_categories = []
            if not should_exclude_category("上装") and not any("T恤" in item or "衬衫" in item or "卫衣" in item or "针织衫" in item or "POLO" in item or "吊带" in item or "毛衣" in item for item in selected_items):
                available_categories.append("上装")
            if not should_exclude_category("裤子") and not any("裤" in item or "短裤" in item or "长裤" in item or "运动裤" in item or "工装裤" in item for item in selected_items):
                available_categories.append("下装")
            if not should_exclude_category("外套") and not any("外套" in item or "风衣" in item or "夹克" in item or "开衫" in item for item in selected_items):
                available_categories.append("外套")
            if not should_exclude_category("鞋子") and not any("鞋" in item for item in selected_items):
                available_categories.append("鞋履")
            if not should_exclude_category("连衣裙") and not any("连衣裙" in item or "连体" in item or "礼服" in item for item in selected_items):
                available_categories.append("连衣裙 & 连体装")
            
            if available_categories:
                category = random.choice(available_categories)
                if category in recommendation_items:
                    filtered_items = filter_items_by_category(recommendation_items[category], category)
                    if filtered_items:
                        selected_items.append(random.choice(filtered_items))
            else:
                # 如果所有类别都被排除了，不再添加
                break
    
    # 限制最多5项，避免推荐过长
    if len(selected_items) > 5:
        selected_items = selected_items[:5]
    
    # 最终过滤：确保推荐搭配中不包含与识别出的类别相同的项（双重检查）
    final_selected_items = []
    for item in selected_items:
        item_cat = get_item_category(item)
        # 如果识别出裤子，确保推荐搭配中不包含任何包含"裤"字的项
        if category_cn in ["裤子", "下装"]:
            if "裤" in item:
                continue  # 跳过包含"裤"字的项
        # 如果识别出上衣，确保推荐搭配中不包含上装
        elif category_cn in ["上衣"]:
            if any(keyword in item for keyword in ["T恤", "衬衫", "卫衣", "针织衫", "POLO", "吊带", "毛衣", "上衣"]):
                continue
        # 如果识别出连衣裙，确保推荐搭配中不包含连衣裙
        elif category_cn in ["连衣裙", "裙子"]:
            if any(keyword in item for keyword in ["连衣裙", "连体", "礼服", "裙子"]):
                continue
        # 如果识别出外套，确保推荐搭配中不包含外套
        elif category_cn in ["外套"]:
            if any(keyword in item for keyword in ["外套", "风衣", "夹克", "开衫"]):
                continue
        
        # 使用should_exclude_category进行更精确的检查
        if not should_exclude_category(item_cat):
            final_selected_items.append(item)
    
    # 如果过滤后没有项了，至少保留一些项（但确保不包含同类型）
    if not final_selected_items and selected_items:
        # 从推荐库中选择其他类型的项
        for item in selected_items:
            item_cat = get_item_category(item)
            if not should_exclude_category(item_cat):
                final_selected_items.append(item)
                if len(final_selected_items) >= 3:
                    break
    
    # 生成推荐理由（只包含推荐内容，不包含识别出的服装信息）
    reason_parts = []
    
    # 确保推荐搭配更丰富（3-5项）
    final_recommendations = []
    
    if final_selected_items:
        final_recommendations = final_selected_items
    elif selected_items:
        # 如果最终过滤后没有项，使用原始项（但至少确保不包含明显的同类型）
        filtered_fallback = [item for item in selected_items if not should_exclude_category(get_item_category(item))]
        if filtered_fallback:
            final_recommendations = filtered_fallback
    
    # 如果推荐项少于3个，从推荐库中补充更多项
    if len(final_recommendations) < 3:
        # 随机选择更多推荐项，确保多样性
        available_categories = []
        existing_categories = set()
        for item in final_recommendations:
            existing_categories.add(get_item_category(item))
        
        # 根据已识别的类别和已有推荐，确定需要补充的类别
        if not should_exclude_category("上装") and "上装" not in existing_categories:
            available_categories.append("上装")
        if not should_exclude_category("裤子") and "裤子" not in existing_categories:
            available_categories.append("下装")
        if not should_exclude_category("外套") and "外套" not in existing_categories:
            available_categories.append("外套")
        if not should_exclude_category("鞋子") and "鞋子" not in existing_categories:
            available_categories.append("鞋履")
        
        # 随机选择类别并添加推荐项
        while len(final_recommendations) < 5 and available_categories:
            category = random.choice(available_categories)
            if category in recommendation_items:
                filtered_items = filter_items_by_category(recommendation_items[category], category)
                if filtered_items:
                    new_item = random.choice(filtered_items)
                    if new_item not in final_recommendations:
                        final_recommendations.append(new_item)
                        existing_categories.add(get_item_category(new_item))
            available_categories.remove(category)
    
    # 限制最多5项
    if len(final_recommendations) > 5:
        final_recommendations = final_recommendations[:5]
    
    # 生成推荐理由
    if final_recommendations:
        reason_parts.append(f"推荐搭配：{'、'.join(final_recommendations)}")
    
    # 直接返回推荐理由，不添加套话
    if reason_parts:
        return "".join(reason_parts) + "。"
    else:
        return "为您推荐这套搭配。"

def generate_inspiration_reason(analysis_result: Dict, outfit_items: List, description: str = None) -> str:
    """生成穿搭灵感推荐理由（兼容旧接口）"""
    return generate_rule_based_recommendation_reason(analysis_result, outfit_items)

async def generate_general_recommendations(analysis_result: Dict, llm_service: LLMService = None) -> Dict:
    """生成通用推荐建议（不依赖LLM）"""
    style = analysis_result.get("style", "casual")
    color = analysis_result.get("color", "neutral")
    category = (analysis_result.get("category", "top") or "").lower()
    detailed_category = (analysis_result.get("detailed_category", "") or "").lower()
    
    # 判断是否是裙子（包括dress和skirt）
    is_skirt_or_dress = (
        "dress" in category or 
        "skirt" in category or 
        "裙子" in category or
        "dress" in detailed_category or 
        "skirt" in detailed_category or
        "裙子" in detailed_category or
        "连衣裙" in category or
        "连衣裙" in detailed_category
    )
    
    # 根据风格生成建议（如果识别出裙子，不推荐裤子）
    style_suggestions = {
        "casual": [
            {"type": "top", "name": "休闲T恤", "color": color},
            {"type": "bottom", "name": "牛仔裤", "color": "blue"},
            {"type": "shoes", "name": "运动鞋", "color": "white"}
        ],
        "formal": [
            {"type": "top", "name": "正装衬衫", "color": "white"},
            {"type": "bottom", "name": "西装裤", "color": "black"},
            {"type": "shoes", "name": "皮鞋", "color": "black"}
        ],
        "romantic": [
            {"type": "dress", "name": "连衣裙", "color": color},
            {"type": "shoes", "name": "平底鞋", "color": "beige"},
            {"type": "accessories", "name": "项链", "color": "silver"}
        ]
    }
    
    items = style_suggestions.get(style, style_suggestions["casual"])
    
    # 如果识别出裙子，只保留鞋子，过滤掉上衣、外套和裤子
    if is_skirt_or_dress:
        items = [
            item for item in items 
            if item.get("type", "").lower() in ["shoes", "shoe"] and 
            "鞋" in item.get("name", "")
        ]
        # 如果过滤后没有鞋子，添加一个默认鞋子推荐
        if not items:
            items = [{"type": "shoes", "name": "白色运动鞋", "color": "white"}]
    
    # 使用基于规则的推荐理由生成
    style_cn = {
        "casual": "休闲",
        "formal": "正式",
        "sporty": "运动",
        "romantic": "浪漫"
    }.get(style, "休闲")
    
    color_cn = classify_color_cn(color)
    reason = f"基于{style_cn}风格和{color_cn if color_cn != '未知' else ''}色调的通用搭配建议"
    
    return {
        "items": items,
        "reason": reason
    }

@router.get("/body-shape/{body_shape}")
async def get_body_shape_recommendations(
    body_shape: str,
    current_user: User = Depends(get_current_user)
):
    """根据体型获取推荐"""
    try:
        neo4j_service = Neo4jService()
        recommendations = neo4j_service.get_body_shape_recommendations(body_shape)
        neo4j_service.close()
        return recommendations
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取体型推荐失败: {str(e)}"
        )

@router.get("/color-combinations/{base_color}")
async def get_color_combinations(
    base_color: str,
    current_user: User = Depends(get_current_user)
):
    """获取颜色搭配建议"""
    try:
        neo4j_service = Neo4jService()
        combinations = neo4j_service.get_color_combinations(base_color)
        neo4j_service.close()
        return combinations
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取颜色搭配失败: {str(e)}"
        )

@router.get("/style-guidelines/{style}")
async def get_style_guidelines(
    style: str,
    current_user: User = Depends(get_current_user)
):
    """获取风格指导原则"""
    try:
        neo4j_service = Neo4jService()
        guidelines = neo4j_service.get_style_guidelines(style)
        neo4j_service.close()
        return guidelines
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取风格指导失败: {str(e)}"
        )

@router.get("/occasion-requirements/{occasion}")
async def get_occasion_requirements(
    occasion: str,
    current_user: User = Depends(get_current_user)
):
    """获取场合着装要求"""
    try:
        neo4j_service = Neo4jService()
        requirements = neo4j_service.get_occasion_requirements(occasion)
        neo4j_service.close()
        return requirements
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取场合要求失败: {str(e)}"
        )

@router.get("/fabric-recommendations")
async def get_fabric_recommendations(
    season: str,
    occasion: str,
    current_user: User = Depends(get_current_user)
):
    """获取面料推荐"""
    try:
        neo4j_service = Neo4jService()
        recommendations = neo4j_service.get_fabric_recommendations(season, occasion)
        neo4j_service.close()
        return recommendations
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取面料推荐失败: {str(e)}"
        )

@router.get("/outfit-formulas")
async def get_outfit_formulas(
    occasion: str,
    style: str,
    current_user: User = Depends(get_current_user)
):
    """获取搭配公式"""
    try:
        neo4j_service = Neo4jService()
        formulas = neo4j_service.get_outfit_formulas(occasion, style)
        neo4j_service.close()
        return formulas
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取搭配公式失败: {str(e)}"
        )

@router.get("/accessory-recommendations")
async def get_accessory_recommendations(
    clothing_type: str,
    style: str,
    current_user: User = Depends(get_current_user)
):
    """获取配饰推荐"""
    try:
        neo4j_service = Neo4jService()
        recommendations = neo4j_service.get_accessory_recommendations(clothing_type, style)
        neo4j_service.close()
        return recommendations
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取配饰推荐失败: {str(e)}"
        )

@router.post("/search")
async def search_knowledge_base(
    keywords: List[str],
    current_user: User = Depends(get_current_user)
):
    """搜索知识库"""
    try:
        neo4j_service = Neo4jService()
        results = neo4j_service.search_by_keywords(keywords)
        neo4j_service.close()
        return results
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"搜索失败: {str(e)}"
        )

@router.get("/history")
async def get_recommendation_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取推荐历史"""
    # TODO: 实现推荐历史查询
    return {"message": "Recommendation history endpoint - to be implemented"}

"""
Neo4j知识图谱初始化脚本
"""
from app.services.neo4j_service import Neo4jService
import json

def init_knowledge_graph():
    """初始化知识图谱数据"""
    neo4j_service = Neo4jService()
    
    try:
        print("开始初始化知识图谱...")
        
        # 创建基础节点
        neo4j_service.initialize_knowledge_graph()
        print("✓ 基础节点创建完成")
        
        # 创建服装节点
        clothing_data = load_clothing_data()
        for clothing in clothing_data:
            neo4j_service.create_clothing_node(clothing)
        print(f"✓ 创建了 {len(clothing_data)} 个服装节点")
        
        # 创建搭配关系
        create_compatibility_relationships(neo4j_service)
        print("✓ 搭配关系创建完成")
        
        # 创建场合适合关系
        create_occasion_relationships(neo4j_service)
        print("✓ 场合适合关系创建完成")
        
        # 创建天气适合关系
        create_weather_relationships(neo4j_service)
        print("✓ 天气适合关系创建完成")
        
        print("知识图谱初始化完成！")
        
    except Exception as e:
        print(f"初始化失败: {str(e)}")
    finally:
        neo4j_service.close()

def load_clothing_data():
    """加载服装数据"""
    return [
        # 上衣类
        {"id": "shirt_001", "name": "白色衬衫", "category": "top", "subcategory": "shirt", 
         "color": "white", "pattern": "solid", "material": "cotton", "style": "formal"},
        {"id": "tshirt_001", "name": "黑色T恤", "category": "top", "subcategory": "t-shirt", 
         "color": "black", "pattern": "solid", "material": "cotton", "style": "casual"},
        {"id": "sweater_001", "name": "灰色毛衣", "category": "top", "subcategory": "sweater", 
         "color": "gray", "pattern": "solid", "material": "wool", "style": "casual"},
        {"id": "blouse_001", "name": "粉色衬衫", "category": "top", "subcategory": "blouse", 
         "color": "pink", "pattern": "solid", "material": "silk", "style": "romantic"},
        
        # 下装类
        {"id": "jeans_001", "name": "蓝色牛仔裤", "category": "bottom", "subcategory": "jeans", 
         "color": "blue", "pattern": "solid", "material": "denim", "style": "casual"},
        {"id": "trousers_001", "name": "黑色西裤", "category": "bottom", "subcategory": "trousers", 
         "color": "black", "pattern": "solid", "material": "polyester", "style": "formal"},
        {"id": "skirt_001", "name": "黑色短裙", "category": "bottom", "subcategory": "skirt", 
         "color": "black", "pattern": "solid", "material": "polyester", "style": "formal"},
        {"id": "shorts_001", "name": "白色短裤", "category": "bottom", "subcategory": "shorts", 
         "color": "white", "pattern": "solid", "material": "cotton", "style": "casual"},
        
        # 连衣裙类
        {"id": "dress_001", "name": "红色连衣裙", "category": "dress", "subcategory": "casual-dress", 
         "color": "red", "pattern": "solid", "material": "cotton", "style": "romantic"},
        {"id": "dress_002", "name": "黑色连衣裙", "category": "dress", "subcategory": "formal-dress", 
         "color": "black", "pattern": "solid", "material": "polyester", "style": "elegant"},
        
        # 外套类
        {"id": "jacket_001", "name": "黑色夹克", "category": "outerwear", "subcategory": "jacket", 
         "color": "black", "pattern": "solid", "material": "leather", "style": "edgy"},
        {"id": "coat_001", "name": "驼色大衣", "category": "outerwear", "subcategory": "coat", 
         "color": "brown", "pattern": "solid", "material": "wool", "style": "elegant"},
        {"id": "blazer_001", "name": "灰色西装", "category": "outerwear", "subcategory": "blazer", 
         "color": "gray", "pattern": "solid", "material": "wool", "style": "formal"},
        
        # 鞋子类
        {"id": "sneakers_001", "name": "白色运动鞋", "category": "shoes", "subcategory": "sneakers", 
         "color": "white", "pattern": "solid", "material": "canvas", "style": "sporty"},
        {"id": "heels_001", "name": "黑色高跟鞋", "category": "shoes", "subcategory": "heels", 
         "color": "black", "pattern": "solid", "material": "leather", "style": "elegant"},
        {"id": "boots_001", "name": "棕色靴子", "category": "shoes", "subcategory": "boots", 
         "color": "brown", "pattern": "solid", "material": "leather", "style": "casual"},
    ]

def create_compatibility_relationships(neo4j_service):
    """创建服装兼容性关系"""
    compatibility_rules = [
        # 上衣与下装搭配
        ("shirt_001", "trousers_001", 0.9),
        ("shirt_001", "jeans_001", 0.8),
        ("tshirt_001", "jeans_001", 0.95),
        ("tshirt_001", "shorts_001", 0.9),
        ("sweater_001", "jeans_001", 0.85),
        ("blouse_001", "skirt_001", 0.9),
        
        # 连衣裙搭配
        ("dress_001", "heels_001", 0.9),
        ("dress_002", "heels_001", 0.95),
        
        # 外套搭配
        ("jacket_001", "tshirt_001", 0.8),
        ("jacket_001", "jeans_001", 0.85),
        ("coat_001", "dress_002", 0.9),
        ("blazer_001", "shirt_001", 0.95),
        ("blazer_001", "trousers_001", 0.9),
        
        # 鞋子搭配
        ("sneakers_001", "tshirt_001", 0.9),
        ("sneakers_001", "jeans_001", 0.95),
        ("heels_001", "dress_001", 0.9),
        ("heels_001", "skirt_001", 0.85),
        ("boots_001", "jeans_001", 0.9),
        ("boots_001", "sweater_001", 0.8),
    ]
    
    for item1_id, item2_id, score in compatibility_rules:
        neo4j_service.create_compatibility_relationship(item1_id, item2_id, score)

def create_occasion_relationships(neo4j_service):
    """创建场合适合关系"""
    occasion_rules = [
        # 工作场合
        ("shirt_001", "work", 0.9),
        ("trousers_001", "work", 0.9),
        ("blazer_001", "work", 0.95),
        ("dress_002", "work", 0.85),
        ("heels_001", "work", 0.8),
        
        # 休闲场合
        ("tshirt_001", "casual", 0.95),
        ("jeans_001", "casual", 0.95),
        ("sneakers_001", "casual", 0.9),
        ("sweater_001", "casual", 0.9),
        ("shorts_001", "casual", 0.85),
        
        # 聚会场合
        ("dress_001", "party", 0.9),
        ("dress_002", "party", 0.95),
        ("heels_001", "party", 0.9),
        ("blouse_001", "party", 0.8),
        ("skirt_001", "party", 0.85),
        
        # 约会场合
        ("dress_001", "date", 0.9),
        ("blouse_001", "date", 0.85),
        ("skirt_001", "date", 0.8),
        ("heels_001", "date", 0.9),
        ("coat_001", "date", 0.8),
        
        # 正式场合
        ("blazer_001", "formal_event", 0.95),
        ("dress_002", "formal_event", 0.9),
        ("trousers_001", "formal_event", 0.9),
        ("heels_001", "formal_event", 0.95),
        ("shirt_001", "formal_event", 0.9),
    ]
    
    for clothing_id, occasion, score in occasion_rules:
        neo4j_service.create_suitable_for_relationship(clothing_id, occasion, score)

def create_weather_relationships(neo4j_service):
    """创建天气适合关系"""
    weather_rules = [
        # 晴天适合
        ("tshirt_001", "sunny", 0.9),
        ("shorts_001", "sunny", 0.95),
        ("dress_001", "sunny", 0.85),
        ("sneakers_001", "sunny", 0.8),
        
        # 雨天适合
        ("jacket_001", "rainy", 0.8),
        ("boots_001", "rainy", 0.9),
        ("coat_001", "rainy", 0.85),
        ("trousers_001", "rainy", 0.8),
        
        # 雪天适合
        ("coat_001", "snowy", 0.95),
        ("sweater_001", "snowy", 0.9),
        ("boots_001", "snowy", 0.9),
        ("trousers_001", "snowy", 0.85),
        
        # 阴天适合
        ("sweater_001", "cloudy", 0.9),
        ("jeans_001", "cloudy", 0.85),
        ("blouse_001", "cloudy", 0.8),
        ("boots_001", "cloudy", 0.8),
    ]
    
    for clothing_id, weather, score in weather_rules:
        neo4j_service.create_weather_suitable_relationship(clothing_id, weather, score)

if __name__ == "__main__":
    init_knowledge_graph()

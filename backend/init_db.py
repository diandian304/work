"""
数据库初始化脚本
"""
from app.database import engine, Base
# 显式导入所有模型类，确保它们被注册到Base.metadata
from app.models.user import User, UserPreference
from app.models.clothing import (
    ClothingItem, 
    ClothingTag, 
    Favorite, 
    RecommendationHistory,
    Outfit,
    OutfitItem,
    RecommendationFeedback,
    ImageClassificationCorrection
)

def create_tables():
    """创建所有数据库表"""
    print("=" * 60)
    print("正在创建数据库表...")
    print("=" * 60)
    
    # 显示已注册的表
    registered_tables = list(Base.metadata.tables.keys())
    print(f"\n已注册的表（共 {len(registered_tables)} 个）:")
    for table_name in sorted(registered_tables):
        print(f"  [OK] {table_name}")
    
    print("\n开始创建表...")
    Base.metadata.create_all(bind=engine, checkfirst=True)
    
    print("\n" + "=" * 60)
    print("数据库表创建完成！")
    print("=" * 60)
    
    # 验证表是否创建成功
    print("\n验证表创建状态:")
    from sqlalchemy import inspect
    inspector = inspect(engine)
    existing_tables = inspector.get_table_names()
    
    expected_tables = [
        "users",
        "user_preferences", 
        "clothing_items",
        "clothing_tags",
        "favorites",
        "recommendations_history",
        "outfits",
        "outfit_items",
        "recommendation_feedback",
        "image_classification_corrections"
    ]
    
    success_count = 0
    for table_name in expected_tables:
        if table_name in existing_tables:
            print(f"  [OK] {table_name} - 已存在")
            success_count += 1
        else:
            print(f"  [X] {table_name} - 缺失")
    
    print(f"\n总结: {success_count}/{len(expected_tables)} 个表已创建")

def drop_tables():
    """删除所有数据库表"""
    print("=" * 60)
    print("正在删除数据库表...")
    print("=" * 60)
    Base.metadata.drop_all(bind=engine)
    print("\n数据库表删除完成！")
    print("=" * 60)

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "drop":
        drop_tables()
    else:
        create_tables()

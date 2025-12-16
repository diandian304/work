"""
配置检查脚本
用于验证系统配置是否正确
"""
import os
import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def check_env_file():
    """检查环境变量文件是否存在"""
    print("🔍 检查环境变量文件...")
    
    env_file = Path(".env")
    if not env_file.exists():
        print("❌ .env 文件不存在")
        print("💡 请复制 .env 为 .env 并配置")
        return False
    
    print("✅ .env 文件存在")
    return True

def check_required_configs():
    """检查必需的配置项"""
    print("\n🔍 检查必需配置项...")
    
    try:
        from app.config import settings
        
        required_configs = [
            ("MYSQL_PASSWORD", settings.MYSQL_PASSWORD, "MySQL数据库密码"),
            ("NEO4J_PASSWORD", settings.NEO4J_PASSWORD, "Neo4j数据库密码"),
            ("SECRET_KEY", settings.SECRET_KEY, "JWT密钥"),
            ("CLOUDINARY_CLOUD_NAME", settings.CLOUDINARY_CLOUD_NAME, "Cloudinary云名称"),
            ("CLOUDINARY_API_KEY", settings.CLOUDINARY_API_KEY, "Cloudinary API密钥"),
            ("CLOUDINARY_API_SECRET", settings.CLOUDINARY_API_SECRET, "Cloudinary API密钥"),
        ]
        
        missing_configs = []
        for config_name, config_value, description in required_configs:
            if not config_value or config_value in ["", "your_password", "your_secret_key_here", "your_cloud_name", "your_api_key", "your_api_secret"]:
                missing_configs.append(f"  - {config_name}: {description}")
            else:
                print(f"✅ {config_name}: 已配置")
        
        if missing_configs:
            print("❌ 以下配置项需要设置:")
            for config in missing_configs:
                print(config)
            return False
        
        print("✅ 所有必需配置项都已设置")
        return True
        
    except Exception as e:
        print(f"❌ 配置检查失败: {str(e)}")
        return False

def check_database_connection():
    """检查数据库连接"""
    print("\n🔍 检查数据库连接...")
    
    try:
        from app.database import engine
        
        # 测试MySQL连接
        with engine.connect() as conn:
            result = conn.execute("SELECT 1")
            print("✅ MySQL数据库连接成功")
        
        return True
        
    except Exception as e:
        print(f"❌ MySQL数据库连接失败: {str(e)}")
        print("💡 请检查数据库是否启动，用户名密码是否正确")
        return False

def check_neo4j_connection():
    """检查Neo4j连接"""
    print("\n🔍 检查Neo4j连接...")
    
    try:
        from app.services.neo4j_service import Neo4jService
        
        neo4j_service = Neo4jService()
        # 测试连接
        result = neo4j_service.driver.session().run("RETURN 1")
        neo4j_service.close()
        
        print("✅ Neo4j数据库连接成功")
        return True
        
    except Exception as e:
        print(f"❌ Neo4j数据库连接失败: {str(e)}")
        print("💡 请检查Neo4j是否启动，用户名密码是否正确")
        return False

def check_cloudinary_connection():
    """检查Cloudinary连接"""
    print("\n🔍 检查Cloudinary连接...")
    
    try:
        from app.services.cloudinary_service import CloudinaryService
        
        # 测试连接（获取账户信息）
        result = CloudinaryService.ping()
        
        print("✅ Cloudinary连接成功")
        return True
        
    except Exception as e:
        print(f"❌ Cloudinary连接失败: {str(e)}")
        print("💡 请检查Cloudinary API密钥是否正确")
        return False

def check_optional_configs():
    """检查可选配置项"""
    print("\n🔍 检查可选配置项...")
    
    try:
        from app.config import settings
        
        optional_configs = [
            ("OPENAI_API_KEY", settings.OPENAI_API_KEY, "OpenAI API密钥"),
            ("AMAP_API_KEY", settings.AMAP_API_KEY, "高德地图API密钥"),
            ("WEATHER_API_KEY", settings.WEATHER_API_KEY, "天气API密钥"),
            ("VIRTUAL_TRYON_API_KEY", settings.VIRTUAL_TRYON_API_KEY, "虚拟试衣API密钥"),
        ]
        
        configured_count = 0
        for config_name, config_value, description in optional_configs:
            if config_value and config_value not in ["", "your_openai_api_key", "your_amap_api_key", "your_weather_api_key", "your_virtual_tryon_api_key"]:
                print(f"✅ {config_name}: 已配置")
                configured_count += 1
            else:
                print(f"⚠️  {config_name}: 未配置 ({description})")
        
        print(f"\n📊 可选配置完成度: {configured_count}/{len(optional_configs)}")
        
        if configured_count == 0:
            print("💡 建议至少配置OpenAI API密钥以获得更好的推荐体验")
        
        return True
        
    except Exception as e:
        print(f"❌ 可选配置检查失败: {str(e)}")
        return False

def main():
    """主函数"""
    print("🚀 智能穿搭推荐系统 - 配置检查工具")
    print("=" * 50)
    
    # 检查结果
    checks = [
        ("环境变量文件", check_env_file),
        ("必需配置项", check_required_configs),
        ("MySQL数据库", check_database_connection),
        ("Neo4j数据库", check_neo4j_connection),
        ("Cloudinary服务", check_cloudinary_connection),
        ("可选配置项", check_optional_configs),
    ]
    
    results = []
    for check_name, check_func in checks:
        try:
            result = check_func()
            results.append((check_name, result))
        except Exception as e:
            print(f"❌ {check_name}检查出错: {str(e)}")
            results.append((check_name, False))
    
    # 输出总结
    print("\n" + "=" * 50)
    print("📋 配置检查总结:")
    
    passed = 0
    for check_name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"  {check_name}: {status}")
        if result:
            passed += 1
    
    print(f"\n📊 总体结果: {passed}/{len(results)} 项检查通过")
    
    if passed == len(results):
        print("🎉 所有配置检查都通过了！系统可以正常运行。")
    elif passed >= 4:  # 至少通过必需配置
        print("⚠️  基本配置已就绪，但建议完善可选配置以获得更好体验。")
    else:
        print("❌ 配置不完整，请根据上述提示修复配置问题。")
        print("💡 参考 CONFIGURATION_GUIDE.md 获取详细配置说明")

if __name__ == "__main__":
    main()

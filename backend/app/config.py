"""
应用配置文件
用于管理应用程序的所有配置项，包括数据库连接、API密钥等
使用python-decouple库从环境变量中读取配置，支持.env文件
"""
from decouple import config
from typing import List

class Settings:
    """
    应用配置类
    使用python-decouple库从环境变量中读取配置
    支持.env文件和环境变量两种方式
    """
    
    # ==================== MySQL数据库配置 ====================
    # MySQL数据库连接配置
    # 用于存储用户信息、服装数据、收藏等结构化数据
    MYSQL_HOST: str = config("MYSQL_HOST", default="localhost")  # 数据库主机地址
    MYSQL_PORT: int = config("MYSQL_PORT", default=3306, cast=int)  # 数据库端口
    MYSQL_USER: str = config("MYSQL_USER", default="root")  # 数据库用户名
    MYSQL_PASSWORD: str = config("MYSQL_PASSWORD", default="123456")  # 更换为自己的密钥
    MYSQL_DATABASE: str = config("MYSQL_DATABASE", default="fashion_recommendation")  # 数据库名称
    
    # ==================== Neo4j图数据库配置 ====================
    # Neo4j图数据库连接配置
    # 用于存储穿搭知识图谱，包括体型、颜色、风格等节点和关系
    NEO4J_URI: str = config("NEO4J_URI", default="bolt://localhost:7687")  # Neo4j连接URI
    NEO4J_USER: str = config("NEO4J_USER", default="neo4j")  # Neo4j用户名
    NEO4J_PASSWORD: str = config("NEO4J_PASSWORD", default="12345678")  # 更换为自己的密钥
    
    # ==================== JWT认证配置 ====================
    # JWT Token认证配置
    # 用于用户登录认证和API访问控制
    SECRET_KEY: str = config("SECRET_KEY", default="AZ`z]eED~@9u'k@")  # 更换为自己的密钥
    ALGORITHM: str = config("ALGORITHM", default="HS256")  # JWT签名算法
    ACCESS_TOKEN_EXPIRE_MINUTES: int = config("ACCESS_TOKEN_EXPIRE_MINUTES", default=30, cast=int)  # Token过期时间（分钟）
    
    # ==================== Cloudinary云存储配置 ====================
    # Cloudinary云存储服务配置
    # 用于存储用户上传的服装图片，提供CDN加速
    CLOUDINARY_CLOUD_NAME: str = config("CLOUDINARY_CLOUD_NAME", default="dku7sdpyj")  # 更换为自己的密钥
    CLOUDINARY_API_KEY: str = config("CLOUDINARY_API_KEY", default="299342249736442")  # 更换为自己的密钥
    CLOUDINARY_API_SECRET: str = config("CLOUDINARY_API_SECRET", default="jyfc62vvhf1ZXB8pDYYopy0_DeU")  # 更换为自己的密钥
    
    # ==================== 第三方API配置 ====================
    # 大语言模型API配置
    # 用于生成智能推荐理由和穿搭建议
    # 支持硅基流动API和OpenAI API
    SILICONFLOW_API_KEY: str = config("SILICONFLOW_API_KEY", default="sk-ljfigscuddmvvxicfhbjxcrviofuggvpzxcjzhjlczygqpzd")  # 硅基流动 API密钥
    SILICONFLOW_API_BASE: str = config("SILICONFLOW_API_BASE", default="https://api.siliconflow.cn/v1")  # 硅基流动 API基础URL
    SILICONFLOW_MODEL: str = config("SILICONFLOW_MODEL", default="deepseek-chat")  # 硅基流动模型名称

    # 高德地图API配置
    # 用于获取地理位置和天气信息
    AMAP_API_KEY: str = config("AMAP_API_KEY", default="")  # 更换为自己的密钥
    
    # 天气API配置
    # 用于获取实时天气信息
    WEATHER_API_KEY: str = config("WEATHER_API_KEY", default="")  # 更换为自己的密钥
    
    # 虚拟试衣API配置
    # 用于提供虚拟试衣功能
    VIRTUAL_TRYON_API_KEY: str = config("VIRTUAL_TRYON_API_KEY", default="r8_e9v5TGWuwujf6ouByZ0E2Jal6U1qZlq4KO6IY")  # 更换为自己的密钥
    VIRTUAL_TRYON_API_URL: str = config("VIRTUAL_TRYON_API_URL", default="https://replicate.com/")  # 更换为自己的密钥
    
    # ==================== 应用配置 ====================
    # 调试模式配置
    DEBUG: bool = config("DEBUG", default=True, cast=bool)  # 是否开启调试模式
    
    # CORS跨域配置
    # 允许跨域访问的前端域名列表
    CORS_ORIGINS: List[str] = config("CORS_ORIGINS", default="http://localhost:3000,http://localhost:5173", cast=lambda v: [s.strip() for s in v.split(',')])
    
    @property
    def mysql_database_url(self) -> str:
        """
        生成MySQL数据库连接URL
        格式: mysql+pymysql://用户名:密码@主机:端口/数据库名
        """
        return f"mysql+pymysql://{self.MYSQL_USER}:{self.MYSQL_PASSWORD}@{self.MYSQL_HOST}:{self.MYSQL_PORT}/{self.MYSQL_DATABASE}"

# 创建全局配置实例
# 在应用启动时自动从环境变量或.env文件中读取配置
settings = Settings()

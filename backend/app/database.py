"""
数据库连接配置模块
用于配置MySQL数据库连接和会话管理
使用SQLAlchemy ORM进行数据库操作
"""
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from .config import settings

# ==================== 数据库引擎配置 ====================
# 创建MySQL数据库引擎
# echo=True时会在控制台输出SQL语句，便于调试
engine = create_engine(
    settings.mysql_database_url,  # 从配置文件获取数据库连接URL
    echo=settings.DEBUG,          # 调试模式下显示SQL语句
    pool_pre_ping=True,           # 连接池预检查，确保连接有效
    pool_recycle=300              # 连接回收时间（秒）
)

# ==================== 会话工厂配置 ====================
# 创建数据库会话工厂
# autocommit=False: 手动提交事务
# autoflush=False: 手动刷新会话
SessionLocal = sessionmaker(
    autocommit=False,  # 不自动提交
    autoflush=False,   # 不自动刷新
    bind=engine        # 绑定到数据库引擎
)

# ==================== 基础模型类 ====================
# 创建所有数据模型的基础类
# 所有模型类都继承自这个Base类
Base = declarative_base()

def get_db():
    """
    获取数据库会话的依赖注入函数
    用于FastAPI的依赖注入系统
    
    Yields:
        Session: SQLAlchemy数据库会话对象
        
    Note:
        使用yield确保会话在使用后正确关闭
        即使发生异常也会执行finally块
    """
    db = SessionLocal()
    try:
        yield db  # 返回数据库会话
    finally:
        db.close()  # 确保会话被正确关闭

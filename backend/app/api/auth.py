"""
用户认证相关API模块
提供用户注册、登录、JWT Token管理等功能
使用OAuth2密码持有者模式进行身份验证
"""
import logging
import sys
import os
from fastapi import APIRouter, Depends, HTTPException, status

# 获取日志文件路径
BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LOG_FILE = os.path.join(BACKEND_DIR, "backend_request.log")
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from jose import JWTError, jwt
from passlib.context import CryptContext

from ..database import get_db
from ..models.user import User
from ..schemas.user import UserCreate, UserResponse, Token, TokenData, UserLogin
from ..config import settings

logger = logging.getLogger(__name__)

# ==================== 路由配置 ====================
# 创建认证相关的API路由
router = APIRouter()

# ==================== 密码加密配置 ====================
# 密码加密上下文，使用bcrypt算法
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# ==================== OAuth2配置 ====================
# OAuth2密码持有者，用于JWT Token验证
# tokenUrl指定获取token的端点
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/auth/login")

# ==================== 密码处理函数 ====================

def verify_password(plain_password: str, hashed_password: str) -> bool:
    #验证密码是否匹配
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    #生成密码哈希
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: timedelta = None) -> str:
    #创建JWT访问令牌
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt

def authenticate_user(db: Session, username: str, password: str):

    user = db.query(User).filter(User.username == username).first()
    if not user:
        return False
    if not verify_password(password, user.hashed_password):
        return False
    return user

# ==================== 依赖注入函数 ====================

async def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:

    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        # 解码JWT token
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
        token_data = TokenData(username=username)
    except JWTError:
        raise credentials_exception
    
    # 从数据库获取用户
    user = db.query(User).filter(User.username == token_data.username).first()
    if user is None:
        raise credentials_exception
    return user

# ==================== API端点 ====================

@router.post(
    "/register", 
    response_model=UserResponse, 
    status_code=status.HTTP_201_CREATED,
    summary="用户注册",
    description="创建新用户账户，需要提供用户名、邮箱、密码和基本信息"
)
async def register(user: UserCreate, db: Session = Depends(get_db)):
    import traceback
    
    try:
        # === 多重输出 ===
        msg = f"[REGISTER HANDLER] username={user.username}, email={user.email}\n"
        
        # 所有可能的输出方式
        try:
            sys.stdout.write(msg)
            sys.stderr.write(msg)
            sys.__stdout__.write(msg)
            sys.__stderr__.write(msg)
            print(msg, end='', flush=True)
        except:
            pass
        
        logger.info(f"[注册] 收到注册请求: username={user.username}, email={user.email}")
        
        # 写入文件
        try:
            with open(LOG_FILE, "a", encoding="utf-8", errors="ignore") as f:
                f.write(msg)
                f.flush()
                os.fsync(f.fileno())
        except Exception as e:
            error_msg = f"[REGISTER FILE ERROR] {e}\n文件路径: {LOG_FILE}\n"
            try:
                sys.stdout.write(error_msg)
                sys.__stdout__.write(error_msg)
                print(error_msg, end='', flush=True)
            except:
                pass
        
        # 检查用户名是否已存在
        if db.query(User).filter(User.username == user.username).first():
            logger.warning(f"[注册] 用户名已存在: {user.username}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username already registered"
            )
        
        # 检查邮箱是否已存在
        if db.query(User).filter(User.email == user.email).first():
            logger.warning(f"[注册] 邮箱已存在: {user.email}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
        
        logger.info(f"[注册] 开始创建用户: {user.username}")
        
        # 创建新用户
        hashed_password = get_password_hash(user.password)
        logger.debug(f"[注册] 密码已哈希")
        
        db_user = User(
            username=user.username,
            email=user.email,
            hashed_password=hashed_password,
            height=user.height,
            weight=user.weight,
            bust=user.bust,
            waist=user.waist,
            hips=user.hips,
            body_type=user.body_type
        )
        
        logger.debug(f"[注册] User对象已创建")
        db.add(db_user)
        logger.debug(f"[注册] 准备提交到数据库")
        db.commit()
        logger.info(f"[注册] 数据库提交成功")
        db.refresh(db_user)
        logger.info(f"[注册] 用户创建成功: ID={db_user.id}")
        
        # 自动创建默认的用户偏好设置
        try:
            from ..models.user import UserPreference
            from datetime import datetime
            default_preferences = UserPreference(
                user_id=db_user.id,
                preferred_styles=None,
                preferred_colors=None,
                preferred_seasons=None,
                preferred_occasions=None,
                budget_range=None,
                brand_preferences=None,
                created_at=datetime.now(),
                updated_at=None
            )
            db.add(default_preferences)
            db.commit()
            logger.info(f"[注册] 已为用户创建默认偏好设置: user_id={db_user.id}")
        except Exception as e:
            # 偏好设置创建失败不影响注册流程
            logger.warning(f"[注册] 创建默认偏好设置失败: {str(e)}")
            db.rollback()
        
        return db_user
    
    except HTTPException:
        # 重新抛出HTTP异常
        raise
    except Exception as e:
        # 捕获其他异常并详细记录
        error_msg = str(e)
        error_traceback = traceback.format_exc()
        logger.error(f"[注册]  错误发生: {error_msg}")
        logger.error(f"[注册]  错误堆栈:\n{error_traceback}")
        
        # 回滚数据库事务
        try:
            db.rollback()
            logger.info(f"[注册] 数据库已回滚")
        except Exception as rollback_error:
            logger.error(f"[注册] 回滚失败: {rollback_error}")
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"用户注册失败: {error_msg}"
        )

@router.post(
    "/login", 
    response_model=Token,
    summary="用户登录",
    description="用户登录获取JWT访问令牌",
    tags=["🔐 用户认证"]
)
async def login(user_login: UserLogin, db: Session = Depends(get_db)):
    """
    用户登录接口
    
    Args:
        user_login (UserLogin): 登录请求数据（JSON格式）
        db (Session): 数据库会话
        
    Returns:
        Token: 包含访问令牌和令牌类型
        
    Raises:
        HTTPException: 用户名或密码错误时抛出401错误
    """
    user = authenticate_user(db, user_login.username, user_login.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # 创建访问令牌
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    
    return {"access_token": access_token, "token_type": "bearer"}

@router.get(
    "/me", 
    response_model=UserResponse,
    summary="获取当前用户信息",
    description="获取当前登录用户的详细信息"
)
async def read_users_me(current_user: User = Depends(get_current_user)):

    return current_user

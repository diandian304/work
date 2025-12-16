"""
FastAPI应用主文件
智能穿搭推荐系统的核心应用入口
提供RESTful API接口，支持用户管理、服装管理、智能推荐等功能
"""
import logging
import sys
import os

# 获取backend目录的绝对路径（用于日志文件）
BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG_FILE = os.path.join(BACKEND_DIR, "backend_request.log")

# 配置日志 - 自定义日志格式
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - [%(levelname)s] - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stderr)  # 使用stderr输出
    ],
    force=True  # 强制重新配置日志
)

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

# 确保日志能够输出
logger.info("日志系统初始化完成")

# 同时输出到stdout作为备用
print("日志系统初始化完成 - print输出", file=sys.stderr)
sys.stderr.flush()

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from .config import settings
from .api import auth, user, clothing, recommendation, weather

# ==================== FastAPI应用配置 ====================
# 创建FastAPI应用实例
# 配置应用的基本信息和元数据
app = FastAPI(
    title="智能穿搭推荐系统 API",                    # API标题
    description="""
    ## 智能穿搭推荐系统
    
    基于深度学习和知识图谱的智能穿搭推荐系统，提供以下核心功能：
    
    ###  核心功能
    - **用户管理**: 注册登录、个人信息、体型分析
    - **服装管理**: 图片上传、AI分类、标签管理、收藏功能
    - **智能推荐**: 基于天气、场合、风格、体型的多维度推荐
    - **穿搭灵感**: 图片分析、AI识别、搭配建议
    - **知识图谱**: 专业的穿搭规则和指导原则
    
    ###  技术特色
    - **深度学习**: 服装分类、图像分析、风格识别
    - **知识图谱**: 基于专业穿搭规则的智能推荐
    - **多维度推荐**: 天气、场合、风格、体型的综合考量
    - **实时分析**: 图片上传即时分析和推荐
    - **个性化定制**: 基于用户偏好的精准推荐
    
    ###  API文档
    - **Swagger UI**: 交互式API文档
    - **ReDoc**: 详细的API参考文档
    - **OpenAPI**: 标准化的API规范
    """,
    version="1.0.0",                                    # API版本
    docs_url="/docs",                                   # Swagger UI路径
    redoc_url="/redoc",                                 # ReDoc路径
    contact={                                           # 联系信息
        "name": "智能穿搭推荐系统团队",
        "email": "support@fashion-ai.com",
    },
    license_info={                                      # 许可证信息
        "name": "MIT License",
        "url": "https://opensource.org/licenses/MIT",
    }
)

# ==================== 应用生命周期事件 ====================
@app.on_event("startup")
async def startup_event():
    """应用启动时的生命周期事件"""
    logger.info("=" * 50)
    logger.info("FastAPI应用启动完成")
    logger.info("=" * 50)
    # 多重输出
    msg = "=" * 50 + "\nFastAPI应用启动完成 - startup事件\n" + "=" * 50 + "\n"
    sys.stderr.write(msg)
    sys.stderr.flush()
    try:
        with open(LOG_FILE, "a", encoding="utf-8", errors="ignore") as f:
            f.write(msg)
            f.flush()
            os.fsync(f.fileno())  # 强制刷新到磁盘
    except Exception as e:
        error_msg = f"写入日志文件失败: {e}\n"
        sys.stderr.write(error_msg)
        sys.stderr.flush()

# ==================== 请求日志中间件 ====================
# 记录所有请求，帮助调试
# 注意：必须在CORS之前注册，才能捕获所有请求（包括OPTIONS预检请求）
@app.middleware("http")
async def log_requests(request, call_next):
    """
    请求日志中间件
    最外层异常捕获，确保即使出错也能记录
    """
    import time
    
    # === 立即输出，不使用 try-except ===
    test_msg = f"[MIDDLEWARE ENTRY] {request.method} {request.url.path}\n"
    
    # 直接写入，不捕获异常
    sys.stdout.write(test_msg)
    sys.stdout.flush()
    sys.stderr.write(test_msg)
    sys.stderr.flush()
    sys.__stdout__.write(test_msg)
    sys.__stdout__.flush()
    sys.__stderr__.write(test_msg)
    sys.__stderr__.flush()
    print(test_msg, end='', flush=True)
    
    # 强制使用 logging
    logging.info(test_msg.strip())
    
    # 写入文件
    with open(LOG_FILE, "a", encoding="utf-8", errors="ignore") as f:
        f.write(test_msg)
        f.flush()
        os.fsync(f.fileno())
    
    # === 最外层异常捕获 ===
    try:
        
        # === 记录开始时间 ===
        start_time = time.time()
        
        # === 如果是POST/PUT/PATCH请求，记录body ===
        if request.method in ["POST", "PUT", "PATCH"]:
            # 检查是否是文件上传请求（multipart/form-data）
            content_type = request.headers.get("content-type", "").lower()
            is_multipart = "multipart/form-data" in content_type
            
            # 对于文件上传请求，跳过body读取，避免破坏multipart解析
            if is_multipart:
                # 只记录简单的日志，不读取body
                body_msg = f"[BODY] {request.url.path}: [Multipart file upload, skipping body read]\n"
                try:
                    sys.stdout.write(body_msg)
                    sys.stderr.write(body_msg)
                    sys.__stdout__.write(body_msg)
                    print(body_msg, end='', flush=True)
                except:
                    pass
                try:
                    with open(LOG_FILE, "a", encoding="utf-8", errors="ignore") as f:
                        f.write(body_msg)
                        f.flush()
                        os.fsync(f.fileno())
                except:
                    pass
            else:
                # 对于非文件上传请求，正常读取body
                try:
                    body_bytes = await request.body()
                    if body_bytes:
                        # 尝试解码为文本
                        try:
                            body_str = body_bytes.decode('utf-8')
                            body_msg = f"[BODY] {request.url.path}: {body_str[:200]}\n"
                        except UnicodeDecodeError:
                            # 如果无法解码，记录为二进制数据
                            body_size = len(body_bytes)
                            body_msg = f"[BODY] {request.url.path}: [Binary data, size: {body_size} bytes]\n"
                        
                        # 多重输出
                        try:
                            sys.stdout.write(body_msg)
                            sys.stderr.write(body_msg)
                            sys.__stdout__.write(body_msg)
                            print(body_msg, end='', flush=True)
                        except:
                            pass
                        try:
                            with open(LOG_FILE, "a", encoding="utf-8", errors="ignore") as f:
                                f.write(body_msg)
                                f.flush()
                                os.fsync(f.fileno())
                        except:
                            pass
                        # 重新创建request对象
                        async def receive():
                            return {"type": "http.request", "body": body_bytes}
                        request._receive = receive
                except Exception as e:
                    body_error = f"[BODY ERROR] {e}\n"
                    # 多重输出
                    try:
                        sys.stdout.write(body_error)
                        sys.stderr.write(body_error)
                        sys.__stdout__.write(body_error)
                        print(body_error, end='', flush=True)
                    except:
                        pass
        
        # === 调用下一个中间件/路由处理函数 ===
        response = await call_next(request)
        
        # === 记录响应 ===
        process_time = time.time() - start_time
        success_msg = f"[RESPONSE] {request.method} {request.url.path} -> {response.status_code} ({process_time:.3f}s)\n"
        
        # 多重输出
        try:
            sys.stdout.write(success_msg)
            sys.stderr.write(success_msg)
            sys.__stdout__.write(success_msg)
            print(success_msg, end='', flush=True)
        except:
            pass
        
        try:
            with open(LOG_FILE, "a", encoding="utf-8", errors="ignore") as f:
                f.write(success_msg)
                f.flush()
                os.fsync(f.fileno())
        except:
            pass
        
        logger.info(f"[RESPONSE] {request.method} {request.url.path} -> {response.status_code}")
        
        return response
        
    except Exception as e:
        # === 中间件本身的错误 ===
        import traceback
        error_msg = f"[MIDDLEWARE ERROR] {type(e).__name__}: {str(e)}\n路径: {request.url.path}\n"
        traceback_msg = traceback.format_exc()
        
        # 多重输出错误信息
        try:
            sys.stdout.write(error_msg + traceback_msg)
            sys.stderr.write(error_msg + traceback_msg)
            sys.__stdout__.write(error_msg + traceback_msg)
            print(error_msg + traceback_msg, end='', flush=True)
        except:
            pass
        
        try:
            with open(LOG_FILE, "a", encoding="utf-8", errors="ignore") as f:
                f.write(error_msg + traceback_msg + "\n")
                f.flush()
                os.fsync(f.fileno())
        except:
            pass
        
        # 即使出错，也继续处理请求
        try:
            return await call_next(request)
        except Exception as e2:
            critical_msg = f"[CRITICAL] call_next also failed: {e2}\n"
            # 多重输出
            try:
                sys.stdout.write(critical_msg)
                sys.stderr.write(critical_msg)
                sys.__stdout__.write(critical_msg)
                print(critical_msg, end='', flush=True)
            except:
                pass
            raise

# ==================== CORS跨域配置 ====================
# 配置跨域资源共享中间件
# 允许前端应用访问后端API
# 注意：在日志中间件之后注册，这样日志中间件可以记录所有请求
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,  # 允许的源域名列表
    allow_credentials=True,               # 允许携带认证信息
    allow_methods=["*"],                  # 允许的HTTP方法
    allow_headers=["*"],                  # 允许的请求头
)

# ==================== 全局异常处理器 ====================
# 捕获所有未处理的异常，记录详细错误信息

@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    import traceback
    error_type = type(exc).__name__
    error_msg = str(exc)
    error_traceback = traceback.format_exc()
    
    # 双重输出确保能看到
    logger.error(f"[全局异常]  错误类型: {error_type}")
    logger.error(f"[全局异常]  错误信息: {error_msg}")
    logger.error(f"[全局异常]  请求路径: {request.url.path}")
    logger.error(f"[全局异常]  错误堆栈:\n{error_traceback}")
    
    # 多重输出
    msg = "=" * 50 + "\n"
    msg += f"[全局异常]  错误类型: {error_type}\n"
    msg += f"[全局异常]  错误信息: {error_msg}\n"
    msg += f"[全局异常]  请求路径: {request.url.path}\n"
    msg += f"[全局异常]  错误堆栈:\n{error_traceback}\n"
    msg += "=" * 50 + "\n"
    sys.stderr.write(msg)
    sys.stderr.flush()
    try:
        with open(LOG_FILE, "a", encoding="utf-8", errors="ignore") as f:
            f.write(msg)
            f.flush()
            os.fsync(f.fileno())
    except Exception as e:
        sys.stderr.write(f"写入异常日志失败: {e}\n")
        sys.stderr.flush()
    
    return JSONResponse(
        status_code=500,
        content={
            "detail": f"服务器内部错误: {error_msg}",
            "error_type": error_type
        }
    )

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc):
    logger.error(f"[验证错误]  请求数据验证失败: {exc.errors()}")
    return JSONResponse(
        status_code=422,
        content={"detail": exc.errors()}
    )

@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request, exc):
    logger.warning(f"[HTTP异常] 状态码: {exc.status_code}, 详情: {exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail}
    )

# ==================== API路由注册 ====================
# 注册各个功能模块的API路由
# 每个路由都有独立的路径前缀和标签

# 用户认证相关API
app.include_router(
    auth.router, 
    prefix="/api/auth", 
    tags=["用户认证"],
    responses={404: {"description": "Not found"}}
)

# 用户管理相关API
app.include_router(
    user.router, 
    prefix="/api/user", 
    tags=["用户管理"],
    responses={404: {"description": "Not found"}}
)

# 服装管理相关API
app.include_router(
    clothing.router, 
    prefix="/api/clothing", 
    tags=["服装管理"],
    responses={404: {"description": "Not found"}}
)

# 智能推荐相关API
app.include_router(
    recommendation.router, 
    prefix="/api/recommendation", 
    tags=["智能推荐"],
    responses={404: {"description": "Not found"}}
)

# 天气和位置相关API
app.include_router(
    weather.router, 
    prefix="/api/weather", 
    tags=["天气服务"],
    responses={404: {"description": "Not found"}}
)

# ==================== 基础API端点 ====================

@app.get(
    "/",
    summary="API根路径",
    description="返回API的基本信息和欢迎消息",
    tags=["系统信息"]
)
async def root():
    """
    API根路径
    
    Returns:
        dict: 包含欢迎消息和API信息的字典
    """
    # === 立即输出，不使用 try-except ===
    msg = "[ROOT HANDLER] / 被调用\n"
    
    # 直接写入，不捕获异常
    sys.stdout.write(msg)
    sys.stdout.flush()
    sys.stderr.write(msg)
    sys.stderr.flush()
    sys.__stdout__.write(msg)
    sys.__stdout__.flush()
    sys.__stderr__.write(msg)
    sys.__stderr__.flush()
    print(msg, end='', flush=True)
    
    # 强制使用 logging
    logging.info(msg.strip())
    
    # 写入文件
    with open(LOG_FILE, "a", encoding="utf-8", errors="ignore") as f:
        f.write(msg)
        f.flush()
        os.fsync(f.fileno())
    
    logger.info("根路径 / 被访问")
    
    return {
        "message": "欢迎使用智能穿搭推荐系统 API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
        "redoc": "/redoc"
    }

@app.get(
    "/health",
    summary="健康检查",
    description="检查API服务的健康状态",
    tags=["系统信息"]
)
async def health_check():
    """
    健康检查端点
    
    Returns:
        dict: 包含服务状态信息的字典
    """
    return {
        "status": "healthy",
        "message": "服务运行正常",
        "version": "1.0.0"
    }

@app.get(
    "/test-log",
    summary="测试日志输出",
    description="测试日志系统是否正常工作",
    tags=["系统信息"]
)
async def test_log():
    """
    测试日志输出端点
    
    用于验证日志系统是否正常工作
    """
    # === 立即输出，不使用任何 try-except ===
    msg = "[TEST LOG HANDLER] /test-log 被调用！！！\n"
    
    # 直接写入，不捕获异常
    sys.stdout.write(msg)
    sys.stdout.flush()
    sys.stderr.write(msg)
    sys.stderr.flush()
    sys.__stdout__.write(msg)
    sys.__stdout__.flush()
    sys.__stderr__.write(msg)
    sys.__stderr__.flush()
    print(msg, end='', flush=True)
    
    # 强制使用 logging
    logging.info(msg.strip())
    logging.warning(msg.strip())
    logging.error(msg.strip())
    
    # 写入文件
    with open(LOG_FILE, "a", encoding="utf-8", errors="ignore") as f:
        f.write(msg)
        f.flush()
        os.fsync(f.fileno())
    
    # 再次输出确认
    confirm_msg = f"[CONFIRM] 日志已写入文件: {LOG_FILE}\n"
    sys.stdout.write(confirm_msg)
    sys.stderr.write(confirm_msg)
    sys.__stdout__.write(confirm_msg)
    print(confirm_msg, end='', flush=True)
    
    return {
        "message": "日志测试完成，请查看后端终端",
        "timestamp": "已记录日志",
        "log_file": LOG_FILE
    }

if __name__ == "__main__":
    # 如果直接运行此文件，使用 hypercorn 启动
    import asyncio
    from hypercorn.config import Config
    from hypercorn.asyncio import serve
    
    config = Config()
    config.bind = ["0.0.0.0:8000"]
    config.accesslog = None
    config.errorlog = None
    
    asyncio.run(serve(app, config))

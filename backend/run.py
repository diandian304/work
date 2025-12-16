"""
启动脚本
使用 Hypercorn 作为 ASGI 服务器
"""
import sys
import os
import logging
import asyncio

# 禁用 Python 输出缓冲
os.environ["PYTHONUNBUFFERED"] = "1"

# 尝试重新配置 stdout/stderr 为无缓冲（Python 3.7+）
try:
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(line_buffering=True, encoding='utf-8')
    if hasattr(sys.stderr, 'reconfigure'):
        sys.stderr.reconfigure(line_buffering=True, encoding='utf-8')
except:
    pass

# 禁用 hypercorn 的默认日志（避免干扰我们的日志）
logging.getLogger("hypercorn").setLevel(logging.WARNING)
logging.getLogger("hypercorn.access").setLevel(logging.WARNING)
logging.getLogger("hypercorn.error").setLevel(logging.WARNING)

from hypercorn.config import Config
from hypercorn.asyncio import serve
from app.main import app

if __name__ == "__main__":
    # 直接写入stderr确认脚本运行
    sys.stderr.write("\n" + "="*60 + "\n")
    sys.stderr.write("启动 FastAPI 服务器 (Hypercorn)...\n")
    sys.stderr.write("="*60 + "\n\n")
    sys.stderr.flush()
    
    # 配置 Hypercorn
    # 注意：accesslog 和 errorlog 只接受字符串：
    #   "-" 表示标准输出/错误输出
    #   文件路径字符串表示写入文件
    #   None 表示禁用
    config = Config()
    config.bind = ["0.0.0.0:8000"]  # 绑定地址和端口
    config.workers = 1  # 单进程，便于调试
    config.accesslog = "-"  # "-" 表示输出到标准输出（stdout）
    config.errorlog = "-"   # "-" 表示输出到标准错误（stderr）
    config.loglevel = "info"  # 日志级别
    # 注意：hypercorn 不支持 use_reloader，需要使用 watchfiles 或手动重启
    
    # 配置 logging 确保输出到控制台
    # 设置根日志记录器，确保所有日志都能输出
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)
    
    # 确保有控制台处理器
    has_console_handler = any(
        isinstance(h, logging.StreamHandler) 
        for h in root_logger.handlers
    )
    if not has_console_handler:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        formatter = logging.Formatter('%(asctime)s - [%(levelname)s] - %(message)s')
        console_handler.setFormatter(formatter)
        root_logger.addHandler(console_handler)
    
    # 启动服务器
    try:
        asyncio.run(serve(app, config))
    except KeyboardInterrupt:
        sys.stderr.write("\n服务器已停止\n")
        sys.stderr.flush()

"""
实时查看日志文件
在另一个终端运行此脚本，实时查看 backend_request.log 的内容
"""
import time
import os
import sys

# 获取日志文件路径
BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_FILE = os.path.join(BACKEND_DIR, "backend_request.log")

def view_logs():
    """实时查看日志文件"""
    print(f"正在监控日志文件: {LOG_FILE}")
    print("按 Ctrl+C 退出")
    print("=" * 60)
    
    if not os.path.exists(LOG_FILE):
        print(f"日志文件不存在: {LOG_FILE}")
        print("等待文件创建...")
        while not os.path.exists(LOG_FILE):
            time.sleep(1)
    
    # 读取文件末尾
    with open(LOG_FILE, 'r', encoding='utf-8', errors='ignore') as f:
        # 移动到文件末尾
        f.seek(0, 2)
        
        try:
            while True:
                line = f.readline()
                if line:
                    print(line, end='')
                    sys.stdout.flush()
                else:
                    time.sleep(0.1)  # 短暂休眠
        except KeyboardInterrupt:
            print("\n停止监控")

if __name__ == "__main__":
    view_logs()




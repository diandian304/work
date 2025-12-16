"""
通用工具函数
"""
import re
import hashlib
from typing import List, Dict, Any
from datetime import datetime

def validate_email(email: str) -> bool:
    """
    验证邮箱格式
    
    Args:
        email: 邮箱地址
        
    Returns:
        bool: 是否有效
    """
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_password(password: str) -> Dict[str, Any]:
    """
    验证密码强度
    
    Args:
        password: 密码
        
    Returns:
        Dict: 验证结果
    """
    result = {
        "is_valid": True,
        "errors": []
    }
    
    if len(password) < 8:
        result["is_valid"] = False
        result["errors"].append("密码长度至少8位")
    
    if not re.search(r'[A-Z]', password):
        result["is_valid"] = False
        result["errors"].append("密码必须包含大写字母")
    
    if not re.search(r'[a-z]', password):
        result["is_valid"] = False
        result["errors"].append("密码必须包含小写字母")
    
    if not re.search(r'\d', password):
        result["is_valid"] = False
        result["errors"].append("密码必须包含数字")
    
    return result

def generate_hash(text: str) -> str:
    """
    生成文本哈希值
    
    Args:
        text: 文本
        
    Returns:
        str: 哈希值
    """
    return hashlib.sha256(text.encode()).hexdigest()

def format_datetime(dt: datetime) -> str:
    """
    格式化日期时间
    
    Args:
        dt: 日期时间对象
        
    Returns:
        str: 格式化后的字符串
    """
    return dt.strftime("%Y-%m-%d %H:%M:%S")

def clean_text(text: str) -> str:
    """
    清理文本（去除特殊字符）
    
    Args:
        text: 原始文本
        
    Returns:
        str: 清理后的文本
    """
    # 去除HTML标签
    text = re.sub(r'<[^>]+>', '', text)
    # 去除多余空格
    text = re.sub(r'\s+', ' ', text)
    # 去除首尾空格
    return text.strip()

def extract_keywords(text: str) -> List[str]:
    """
    提取关键词
    
    Args:
        text: 文本
        
    Returns:
        List[str]: 关键词列表
    """
    # 简单的关键词提取（实际应该使用更复杂的NLP算法）
    words = re.findall(r'\b\w+\b', text.lower())
    
    # 过滤停用词
    stop_words = {'的', '了', '在', '是', '我', '有', '和', '就', '不', '人', '都', '一', '一个', '上', '也', '很', '到', '说', '要', '去', '你', '会', '着', '没有', '看', '好', '自己', '这'}
    
    keywords = [word for word in words if word not in stop_words and len(word) > 1]
    
    return keywords[:10]  # 返回前10个关键词

def calculate_similarity(text1: str, text2: str) -> float:
    """
    计算文本相似度（简单的Jaccard相似度）
    
    Args:
        text1: 文本1
        text2: 文本2
        
    Returns:
        float: 相似度（0-1）
    """
    words1 = set(extract_keywords(text1))
    words2 = set(extract_keywords(text2))
    
    if not words1 and not words2:
        return 1.0
    
    intersection = len(words1.intersection(words2))
    union = len(words1.union(words2))
    
    return intersection / union if union > 0 else 0.0

def validate_image_url(url: str) -> bool:
    """
    验证图片URL格式
    
    Args:
        url: 图片URL
        
    Returns:
        bool: 是否有效
    """
    pattern = r'^https?://.*\.(jpg|jpeg|png|gif|bmp|webp)$'
    return re.match(pattern, url, re.IGNORECASE) is not None

def format_file_size(size_bytes: int) -> str:
    """
    格式化文件大小
    
    Args:
        size_bytes: 字节数
        
    Returns:
        str: 格式化后的大小
    """
    if size_bytes == 0:
        return "0 B"
    
    size_names = ["B", "KB", "MB", "GB", "TB"]
    i = 0
    while size_bytes >= 1024 and i < len(size_names) - 1:
        size_bytes /= 1024.0
        i += 1
    
    return f"{size_bytes:.1f} {size_names[i]}"

def generate_random_string(length: int = 8) -> str:
    """
    生成随机字符串
    
    Args:
        length: 长度
        
    Returns:
        str: 随机字符串
    """
    import random
    import string
    
    return ''.join(random.choices(string.ascii_letters + string.digits, k=length))

def parse_query_params(params: Dict[str, Any]) -> Dict[str, Any]:
    """
    解析查询参数
    
    Args:
        params: 原始参数
        
    Returns:
        Dict: 解析后的参数
    """
    result = {}
    
    for key, value in params.items():
        if value is not None:
            # 处理分页参数
            if key in ['skip', 'limit']:
                result[key] = int(value)
            # 处理布尔参数
            elif value.lower() in ['true', 'false']:
                result[key] = value.lower() == 'true'
            # 处理列表参数
            elif ',' in str(value):
                result[key] = [item.strip() for item in str(value).split(',')]
            else:
                result[key] = value
    
    return result

def safe_get(data: Dict, key: str, default: Any = None) -> Any:
    """
    安全获取字典值
    
    Args:
        data: 字典
        key: 键（支持点号分隔的嵌套键）
        default: 默认值
        
    Returns:
        Any: 值
    """
    keys = key.split('.')
    current = data
    
    for k in keys:
        if isinstance(current, dict) and k in current:
            current = current[k]
        else:
            return default
    
    return current

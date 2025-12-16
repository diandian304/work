# 智能穿搭推荐系统 - 配置指南

## 配置概览

#### 1. 数据库配置
```bash
# MySQL数据库配置
MYSQL_HOST=localhost                    # 数据库主机地址
MYSQL_PORT=3306                        # 数据库端口
MYSQL_USER=root                        # 数据库用户名
MYSQL_PASSWORD=your_password           # 更换为自己的密钥 
MYSQL_DATABASE=fashion_recommendation  # 数据库名称

# Neo4j图数据库配置
NEO4J_URI=bolt://localhost:7687        # Neo4j连接URI
NEO4J_USER=neo4j                       # Neo4j用户名
NEO4J_PASSWORD=your_neo4j_password     # 更换为自己的密钥 
```

#### 2. JWT认证配置
```bash
# JWT Token认证配置
SECRET_KEY=your_secret_key_here        # 更换为自己的密钥 
ALGORITHM=HS256                        # JWT签名算法
ACCESS_TOKEN_EXPIRE_MINUTES=30         # Token过期时间（分钟）
```

#### 3. Cloudinary云存储配置
```bash
# Cloudinary云存储服务配置（用于存储服装图片）
# 注册地址: https://cloudinary.com/
CLOUDINARY_CLOUD_NAME=your_cloud_name  # 更换为自己的密钥 
CLOUDINARY_API_KEY=your_api_key        # 更换为自己的密钥 
CLOUDINARY_API_SECRET=your_api_secret  # 更换为自己的密钥 
```

### 可选配置的API密钥

#### 4. OpenAI API配置（用于生成推荐理由）
```bash
# OpenAI API配置
# 注册地址: https://platform.openai.com/
OPENAI_API_KEY=your_openai_api_key     # 更换为自己的密钥 
```

#### 5. 高德地图API配置（用于获取天气信息）
```bash
# 高德地图API配置
# 注册地址: https://lbs.amap.com/
AMAP_API_KEY=your_amap_api_key         # 更换为自己的密钥
```

#### 6. 天气API配置（备用天气服务）
```bash
# 天气API配置
WEATHER_API_KEY=your_weather_api_key   # 更换为自己的密钥
```

#### 7. 虚拟试衣API配置（第三方虚拟试衣服务）
```bash
# 虚拟试衣API配置
VIRTUAL_TRYON_API_KEY=your_virtual_tryon_api_key  # 更换为自己的密钥 
VIRTUAL_TRYON_API_URL=https://api.example.com/virtual-tryon  # 更换为自己的密钥 
```

##  快速配置步骤

### 1. 复制环境变量文件
```bash
# 复制示例配置文件
cp backend/.env backend/.env
```

### 2. 编辑配置文件
```bash
# 编辑 .env 文件，填入您的实际配置
nano backend/.env
```

### 3. 必须配置的项目

#### 数据库配置
- **MySQL**: 安装MySQL数据库，创建数据库 `fashion_recommendation`
- **Neo4j**: 安装Neo4j数据库，设置用户名和密码

#### 云存储配置
- **Cloudinary**: 注册Cloudinary账户，获取API密钥
  - 访问: https://cloudinary.com/
  - 注册免费账户
  - 获取 Cloud Name、API Key、API Secret

#### JWT密钥
- **SECRET_KEY**: 生成一个强密钥
  ```python
  import secrets
  print(secrets.token_urlsafe(32))
  ```

### 4. 可选配置的项目

#### OpenAI API（推荐理由生成）
- 访问: https://platform.openai.com/
- 注册账户并获取API密钥
- 用于生成智能推荐理由

#### 高德地图API（天气信息）
- 访问: https://lbs.amap.com/
- 注册开发者账户
- 申请Web服务API
- 用于获取实时天气信息

## 配置验证

### 1. 检查配置是否正确
```bash
# 运行配置检查脚本
python backend/check_config.py
```

### 2. 测试数据库连接
```bash
# 测试MySQL连接
python backend/test_mysql.py

# 测试Neo4j连接
python backend/test_neo4j.py
```

### 3. 测试API服务
```bash
# 测试Cloudinary上传
python backend/test_cloudinary.py
```



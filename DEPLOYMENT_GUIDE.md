# 智能穿搭推荐系统 - 部署指南

## 环境要求

### 系统要求
- **操作系统**: Windows 10/11, macOS, Linux
- **Python**: 3.8+ 
- **Node.js**: 16+
- **MySQL**: 8.0+
- **Neo4j**: 4.0+

### 硬件要求
- **内存**: 8GB+ (推荐16GB)
- **存储**: 10GB+ 可用空间
- **CPU**: 4核心+ (推荐8核心)

## 安装步骤

### 1. 克隆项目
```bash
# 克隆项目到本地
git clone <repository-url>
cd bishe4
```

### 2. 后端环境配置

#### 2.1 创建Python虚拟环境
```bash
# 进入后端目录
cd backend

# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate
```

#### 2.2 安装Python依赖
```bash
# 安装依赖包
pip install -r requirements.txt
```

#### 2.3 配置环境变量
```bash
# 复制环境变量模板
copy .env .env

# 编辑配置文件
notepad .env  # Windows
nano .env     # macOS/Linux
```

**必须配置的密钥**:
```bash
# 数据库配置
MYSQL_PASSWORD=your_mysql_password_here
NEO4J_PASSWORD=your_neo4j_password_here

# JWT密钥
SECRET_KEY=your_super_secret_jwt_key_here

# Cloudinary配置
CLOUDINARY_CLOUD_NAME=your_cloudinary_cloud_name
CLOUDINARY_API_KEY=your_cloudinary_api_key
CLOUDINARY_API_SECRET=your_cloudinary_api_secret
```

### 3. 前端环境配置

#### 3.1 安装Node.js依赖
```bash
# 进入前端目录
cd ../frontend

# 安装依赖包
npm install
```

#### 3.2 配置前端代理
编辑 `vite.config.js` 文件，确保代理配置正确：
```javascript
proxy: {
  '/api': {
    target: 'http://localhost:8000',  // 更换为自己的后端地址
    changeOrigin: true
  }
}
```

### 4. 数据库配置

#### 4.1 MySQL数据库
```sql
-- 创建数据库
CREATE DATABASE fashion_recommendation CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- 创建用户（可选）
CREATE USER 'fashion_user'@'localhost' IDENTIFIED BY 'your_password';
GRANT ALL PRIVILEGES ON fashion_recommendation.* TO 'fashion_user'@'localhost';
FLUSH PRIVILEGES;
```

#### 4.2 Neo4j数据库
```bash
# 启动Neo4j服务
# Windows
neo4j.bat console
# macOS/Linux
neo4j console

# 访问 http://localhost:7474
# 默认用户名: neo4j
# 默认密码: neo4j (首次登录需要修改)
```

### 5. 第三方服务配置

#### 5.1 Cloudinary云存储
1. 访问 https://cloudinary.com/
2. 注册免费账户
3. 获取 Cloud Name、API Key、API Secret
4. 在 `.env` 文件中配置

#### 5.2 OpenAI API (可选)
1. 访问 https://platform.openai.com/
2. 注册账户并获取API密钥
3. 在 `.env` 文件中配置

#### 5.3 高德地图API (可选)
1. 访问 https://lbs.amap.com/
2. 注册开发者账户
3. 申请Web服务API
4. 在 `.env` 文件中配置

## 启动服务

### 1. 检查配置
```bash
# 运行配置检查脚本
cd backend
python check_config.py
```

### 2. 初始化数据库
```bash
# 初始化MySQL数据库
python init_db.py

# 构建知识图谱
python build_fashion_knowledge_graph.py
```

### 3. 批量上传数据（可选）
```bash
# 上传服装图片数据
python batch_upload_clothing.py
```

### 4. 启动后端服务
```bash
# 启动FastAPI后端
python run.py

# 或者使用uvicorn
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### 5. 启动前端服务
```bash
# 新开一个终端窗口
cd frontend

# 启动Vue3前端
npm run dev
```

## 访问系统

### 前端应用
- **URL**: http://localhost:5173
- **功能**: 用户界面、服装管理、智能推荐等

### 后端API
- **URL**: http://localhost:8000
- **API文档**: http://localhost:8000/docs
- **ReDoc文档**: http://localhost:8000/redoc

### 数据库管理
- **MySQL**: 使用MySQL Workbench或其他工具
- **Neo4j**: http://localhost:7474

## 验证部署

### 1. 健康检查
```bash
# 检查后端健康状态
curl http://localhost:8000/health

# 检查前端是否正常加载
curl http://localhost:5173
```

### 2. 功能测试
1. 访问前端应用
2. 注册新用户
3. 上传服装图片
4. 测试智能推荐
5. 测试穿搭灵感功能

### 3. 日志检查
```bash
# 查看后端日志
tail -f backend/logs/app.log

# 查看前端构建日志
npm run build
```

## Docker部署（可选）

### 1. 创建Dockerfile
```dockerfile
# 后端Dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### 2. 创建docker-compose.yml
```yaml
version: '3.8'
services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - MYSQL_HOST=mysql
      - NEO4J_URI=bolt://neo4j:7687
    depends_on:
      - mysql
      - neo4j
  
  frontend:
    build: ./frontend
    ports:
      - "5173:5173"
    depends_on:
      - backend
  
  mysql:
    image: mysql:8.0
    environment:
      MYSQL_ROOT_PASSWORD: rootpassword
      MYSQL_DATABASE: fashion_recommendation
    volumes:
      - mysql_data:/var/lib/mysql
  
  neo4j:
    image: neo4j:4.4
    environment:
      NEO4J_AUTH: neo4j/password
    ports:
      - "7474:7474"
      - "7687:7687"
    volumes:
      - neo4j_data:/data

volumes:
  mysql_data:
  neo4j_data:
```

### 3. 启动Docker服务
```bash
# 构建并启动所有服务
docker-compose up -d

# 查看服务状态
docker-compose ps

# 查看日志
docker-compose logs -f
```

##  故障排除
###

#### 1. 数据库连接失败
```bash
# 检查MySQL服务状态
systemctl status mysql  # Linux
brew services list | grep mysql  # macOS

# 检查Neo4j服务状态
systemctl status neo4j  # Linux
brew services list | grep neo4j  # macOS
```

#### 2. 端口冲突
```bash
# 检查端口占用
netstat -tulpn | grep :8000
netstat -tulpn | grep :5173

# 杀死占用端口的进程
kill -9 <PID>
```

#### 3. 依赖安装失败
```bash
# 清理缓存重新安装
pip cache purge
npm cache clean --force

# 使用国内镜像源
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple/
npm install --registry https://registry.npmmirror.com
```

#### 4. 权限问题
```bash
# 修改文件权限
chmod +x backend/start.bat
chmod +x frontend/package.json

# 修改目录权限
chmod -R 755 backend/
chmod -R 755 frontend/
```

### 日志分析

#### 后端日志
```bash
# 查看详细错误日志
tail -f backend/logs/error.log

# 查看访问日志
tail -f backend/logs/access.log
```

#### 前端日志
```bash
# 查看构建日志
npm run build 2>&1 | tee build.log

# 查看开发服务器日志
npm run dev 2>&1 | tee dev.log
```

## 性能优化

### 1. 数据库优化
```sql
-- 创建索引
CREATE INDEX idx_user_username ON users(username);
CREATE INDEX idx_clothing_owner ON clothing_items(owner_id);
CREATE INDEX idx_clothing_category ON clothing_items(category);
```

### 2. 缓存配置
```python
# 添加Redis缓存
pip install redis
```

### 3. 静态资源优化
```javascript
// 启用Gzip压缩
// 配置CDN加速
// 图片懒加载
```

## 安全配置

### 1. 生产环境配置
```bash
# 设置生产环境变量
DEBUG=False
SECRET_KEY=your_production_secret_key
CORS_ORIGINS=["https://yourdomain.com"]
```

### 2. HTTPS配置
```nginx
# Nginx配置示例
server {
    listen 443 ssl;
    server_name yourdomain.com;
    
    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;
    
    location / {
        proxy_pass http://localhost:5173;
    }
    
    location /api {
        proxy_pass http://localhost:8000;
    }
}
```

### 3. 防火墙配置
```bash
# 只开放必要端口
ufw allow 80
ufw allow 443
ufw allow 22
ufw enable
```

## 监控和维护

### 1. 系统监控
```bash
# 监控系统资源
htop
iotop
netstat -tulpn
```

### 2. 日志轮转
```bash
# 配置logrotate
sudo nano /etc/logrotate.d/fashion-app
```

### 3. 定期备份
```bash
# 备份数据库
mysqldump -u root -p fashion_recommendation > backup.sql

# 备份Neo4j
neo4j-admin dump --database=neo4j --to=/backup/neo4j.dump
```



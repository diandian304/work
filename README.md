# 智能穿搭推荐系统
基于深度学习和知识图谱的智能穿搭推荐系统，使用Vue3+FastAPI+MySQL+Neo4j技术栈构建。

## Python版本兼容性
- **测试版本**: Python 3.9.7

##  Pydantic版本兼容性
- **当前版本**: Pydantic 1.10.24

##  大模型API集成
- **主要LLM**: 硅基流动API
- **功能**: 智能推荐理由、穿搭建议、风格分析

## 项目特色
- **AI智能推荐** - 基于深度学习的服装分类和推荐
- **知识图谱** - 使用Neo4j构建穿搭规则知识图谱
- **虚拟试衣** - 集成第三方API实现虚拟试衣功能
- **天气适配** - 实时天气信息驱动的穿搭推荐
- **响应式设计** - 支持桌面端和移动端

## 技术栈
### 前端
- Vue 3 + Composition API
- Element Plus UI组件库
- Pinia状态管理
- Vue Router路由管理
- Vite构建工具
- SCSS样式预处理器

### 后端
- FastAPI Web框架
- SQLAlchemy ORM
- MySQL数据库
- Neo4j图数据库
- JWT身份认证
- Pydantic数据验证

### 第三方服务
- Cloudinary图片存储
- OpenAI LLM API
- 高德地图API
- 天气API
- 虚拟试衣API

## 项目结构

```
├── backend/                 # 后端代码
│   ├── app/
│   │   ├── api/            # API路由
│   │   ├── models/         # 数据库模型
│   │   ├── schemas/        # Pydantic数据模型
│   │   ├── services/       # 业务逻辑服务
│   │   └── utils/          # 工具函数
│   ├── models/             # 深度学习模型
│   └── requirements.txt    # Python依赖
├── frontend/               # 前端代码
│   ├── src/
│   │   ├── api/           # API封装
│   │   ├── components/    # 通用组件
│   │   ├── views/         # 页面组件
│   │   ├── router/        # 路由配置
│   │   ├── store/         # 状态管理
│   │   └── styles/        # 样式文件
│   └── package.json       # 前端依赖
└── README.md              # 项目说明
```

## 核心功能

### 1. 用户管理
- 用户注册登录（JWT认证）
- 个人信息管理（身高、体重、三围、体型）
- 用户偏好设置

### 2. 服装管理
- 服装图片上传（Cloudinary存储）
- 自动标签分类（AI识别）
- 手动标签管理
- 服装筛选和搜索
- 收藏功能

### 3. 智能推荐
- 基于天气的穿搭推荐
- 基于场合的穿搭推荐
- 基于个人偏好的推荐
- 知识图谱驱动的推荐规则

### 4. 穿搭灵感
- 图片上传识别
- 服装风格分析
- 搭配建议生成
- LLM智能建议


## 快速开始

### 环境要求
- **Python**: 3.9.x (推荐3.9.7+)
- **Node.js**: 16+
- **MySQL**: 8.0+
- **Neo4j**: 4.0+

### 手动安装
#### 后端启动

1. **安装Python依赖**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# 检查Python 3.9兼容性
python check_python39_compatibility.py
```

2. **配置环境变量**
```bash
cp .env .env
# 编辑.env文件，填入相应的API密钥和数据库配置
# 重要：配置DeepSeek API密钥用于智能推荐
```

3. **初始化数据库**
```bash
# 创建MySQL数据库
mysql -u root -p
CREATE DATABASE fashion_recommendation;

# 初始化数据库表
python init_db.py

# 构建知识图谱
python build_fashion_knowledge_graph.py
```

4. **启动后端服务**
```bash
python run.py
# 或者
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### 前端启动

1. **安装Node.js依赖**
```bash
cd frontend
npm install
```

2. **启动开发服务器**
```bash
npm run dev
```

3. **访问应用**
```
前端: http://localhost:5173
后端API: http://localhost:8000
API文档: http://localhost:8000/docs
```

### Python 3.9 特殊说明

如果使用Python 3.9，请确保：

1. **检查Python版本**
```bash
python --version
# 应该显示 Python 3.9.x
```

2. **使用兼容的依赖包**
```bash
# 如果遇到安装问题，使用最小依赖包
pip install -r requirements_python39.txt
```

## API文档

启动后端服务后，可以访问以下地址查看API文档：
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 数据库配置

### MySQL配置
创建数据库：
```sql
CREATE DATABASE fashion_recommendation CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### Neo4j配置
1. 下载并安装Neo4j Desktop
2. 创建新数据库
3. 启动数据库服务
4. 配置连接信息

## 第三方服务配置

### Cloudinary
1. 注册Cloudinary账号
2. 获取Cloud Name、API Key、API Secret
3. 在.env文件中配置

### OpenAI
1. 注册OpenAI账号
2. 获取API Key
3. 在.env文件中配置

### 地图和天气API
1. 注册高德地图开发者账号
2. 获取API Key
3. 在.env文件中配置




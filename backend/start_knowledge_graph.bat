@echo off
echo 启动时尚知识图谱构建...
echo.

echo 检查Python环境...
python --version
if %errorlevel% neq 0 (
    echo 错误: Python未安装或未添加到PATH
    pause
    exit /b 1
)

echo.
echo 检查Neo4j连接...
echo 请确保Neo4j数据库正在运行
echo 默认连接: bolt://localhost:7687
echo 用户名: neo4j
echo 密码: password
echo.

echo 开始构建知识图谱...
python run_knowledge_graph.py

echo.
echo 知识图谱构建完成！
echo 您现在可以启动后端服务了。
echo.
pause

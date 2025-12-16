"""
运行知识图谱构建脚本
"""
import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from build_fashion_knowledge_graph import main

if __name__ == "__main__":
    print("开始构建时尚知识图谱...")
    print("请确保Neo4j数据库正在运行...")
    print("默认连接: bolt://localhost:7687")
    print("用户名: neo4j")
    print("密码: password")
    print("-" * 50)
    
    try:
        main()
        print("\n知识图谱构建完成！")
        print("您现在可以使用智能推荐功能了。")
    except Exception as e:
        print(f"\n构建失败: {e}")
        print("请检查Neo4j连接配置和数据库状态。")

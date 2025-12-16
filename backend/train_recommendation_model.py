"""
训练推荐模型的独立脚本
用于为所有用户或指定用户训练深度学习推荐模型
"""
import sys
import os

# 添加项目根目录到路径
backend_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, backend_dir)

from app.database import SessionLocal
from app.services.dl_recommendation_service import DeepRecommendationService
from app.models.user import User

def train_user_model(user_id: int, epochs: int = 50):
    """为指定用户训练推荐模型"""
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            print(f"用户 {user_id} 不存在")
            return
        
        print(f"\n{'='*50}")
        print(f"为用户 {user.id} ({user.username}) 训练模型")
        print(f"{'='*50}")
        
        dl_service = DeepRecommendationService()
        dl_service.train_model(
            db=db,
            user_id=user.id,
            epochs=epochs,
            batch_size=32,
            learning_rate=0.001
        )
        
        print(f"用户 {user.id} 的模型训练完成\n")
    
    except Exception as e:
        print(f"训练用户 {user_id} 的模型时出错: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

def train_all_users(epochs: int = 50):
    """为所有用户训练推荐模型"""
    db = SessionLocal()
    try:
        users = db.query(User).all()
        
        if len(users) == 0:
            print("没有找到任何用户")
            return
        
        print(f"\n找到 {len(users)} 个用户，开始训练模型...\n")
        
        for user in users:
            try:
                print(f"\n{'='*50}")
                print(f"为用户 {user.id} ({user.username}) 训练模型")
                print(f"{'='*50}")
                
                dl_service = DeepRecommendationService()
                dl_service.train_model(
                    db=db,
                    user_id=user.id,
                    epochs=epochs,
                    batch_size=32,
                    learning_rate=0.001
                )
                
                print(f"用户 {user.id} 的模型训练完成\n")
            except Exception as e:
                print(f"训练用户 {user.id} 的模型时出错: {e}")
                import traceback
                traceback.print_exc()
                continue
    
    finally:
        db.close()

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='训练推荐模型')
    parser.add_argument('--user-id', type=int, help='指定用户ID（如果不指定，则为所有用户训练）')
    parser.add_argument('--epochs', type=int, default=50, help='训练轮数（默认50）')
    
    args = parser.parse_args()
    
    if args.user_id:
        train_user_model(args.user_id, args.epochs)
    else:
        train_all_users(args.epochs)




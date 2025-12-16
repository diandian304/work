"""
基于深度学习的个性化推荐服务
使用深度协同过滤和多任务学习模型
"""
import torch
import torch.nn as nn
import torch.nn.functional as F
import numpy as np
from typing import List, Dict, Tuple, Optional
from sqlalchemy.orm import Session
import pickle
import os
from pathlib import Path

class DeepRecommendationModel(nn.Module):
    """深度推荐模型 - 多任务学习架构"""
    
    def __init__(
        self,
        num_users: int,
        num_items: int,
        embedding_dim: int = 64,
        hidden_dims: List[int] = [128, 64, 32],
        num_context_features: int = 20,  # 上下文特征维度（天气、场合、风格等）
        dropout: float = 0.3
    ):
        super(DeepRecommendationModel, self).__init__()
        
        self.embedding_dim = embedding_dim
        
        # 用户和物品嵌入层
        self.user_embedding = nn.Embedding(num_users, embedding_dim)
        self.item_embedding = nn.Embedding(num_items, embedding_dim)
        
        # 上下文特征处理层
        self.context_mlp = nn.Sequential(
            nn.Linear(num_context_features, 32),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(32, 16)
        )
        
        # 深度神经网络层
        input_dim = embedding_dim * 2 + 16  # 用户嵌入 + 物品嵌入 + 上下文特征
        layers = []
        prev_dim = input_dim
        
        for hidden_dim in hidden_dims:
            layers.append(nn.Linear(prev_dim, hidden_dim))
            layers.append(nn.ReLU())
            layers.append(nn.Dropout(dropout))
            prev_dim = hidden_dim
        
        self.deep_layers = nn.Sequential(*layers)
        
        # 多任务输出头
        # 任务1: 推荐分数预测
        self.rating_head = nn.Linear(prev_dim, 1)
        
        # 任务2: 搭配兼容性预测
        self.compatibility_head = nn.Linear(prev_dim, 1)
        
        # 任务3: 风格匹配度预测
        self.style_match_head = nn.Linear(prev_dim, 1)
        
        # 初始化权重
        self._init_weights()
    
    def _init_weights(self):
        """初始化模型权重"""
        nn.init.normal_(self.user_embedding.weight, std=0.01)
        nn.init.normal_(self.item_embedding.weight, std=0.01)
        
        for layer in self.deep_layers:
            if isinstance(layer, nn.Linear):
                nn.init.xavier_uniform_(layer.weight)
                nn.init.zeros_(layer.bias)
    
    def forward(
        self,
        user_ids: torch.LongTensor,
        item_ids: torch.LongTensor,
        context_features: torch.FloatTensor
    ) -> Dict[str, torch.Tensor]:
        """
        前向传播
        
        Args:
            user_ids: 用户ID张量 [batch_size]
            item_ids: 物品ID张量 [batch_size]
            context_features: 上下文特征 [batch_size, num_context_features]
        
        Returns:
            包含多个任务预测结果的字典
        """
        # 获取嵌入向量
        user_emb = self.user_embedding(user_ids)  # [batch_size, embedding_dim]
        item_emb = self.item_embedding(item_ids)  # [batch_size, embedding_dim]
        
        # 处理上下文特征
        context_emb = self.context_mlp(context_features)  # [batch_size, 16]
        
        # 拼接特征
        concat_features = torch.cat([user_emb, item_emb, context_emb], dim=1)
        
        # 深度网络处理
        deep_features = self.deep_layers(concat_features)
        
        # 多任务预测
        rating = torch.sigmoid(self.rating_head(deep_features))  # [batch_size, 1]
        compatibility = torch.sigmoid(self.compatibility_head(deep_features))
        style_match = torch.sigmoid(self.style_match_head(deep_features))
        
        return {
            'rating': rating.squeeze(-1),
            'compatibility': compatibility.squeeze(-1),
            'style_match': style_match.squeeze(-1)
        }


class DeepRecommendationService:
    """深度学习推荐服务"""
    
    def __init__(self, model_path: Optional[str] = None):
        """
        初始化推荐服务
        
        Args:
            model_path: 模型文件路径（如果已训练）
        """
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model = None
        self.user_id_map = {}  # 用户ID映射到模型内部ID
        self.item_id_map = {}  # 物品ID映射到模型内部ID
        self.reverse_user_map = {}  # 反向映射
        self.reverse_item_map = {}  # 反向映射
        
        # 设置模型路径
        if model_path:
            self.model_path = model_path
        else:
            # 使用相对路径
            backend_dir = Path(__file__).parent.parent.parent
            models_dir = backend_dir / "models"
            models_dir.mkdir(exist_ok=True)
            self.model_path = str(models_dir / "recommendation_model.pth")
            self.metadata_path = str(models_dir / "recommendation_metadata.pkl")
        
        # 如果模型文件存在，加载模型
        if os.path.exists(self.model_path) and os.path.exists(self.metadata_path):
            self.load_model()
    
    def build_id_mappings(self, db: Session, user_id: int):
        """
        构建用户和物品的ID映射
        
        Args:
            db: 数据库会话
            user_id: 当前用户ID
        """
        from ..models.clothing import ClothingItem
        from ..models.user import User
        
        # 获取所有用户（包括当前用户）
        users = db.query(User).all()
        self.user_id_map = {user.id: idx for idx, user in enumerate(users)}
        self.reverse_user_map = {idx: user.id for idx, user in enumerate(users)}
        
        # 获取当前用户的所有服装
        user_clothing = db.query(ClothingItem).filter(
            ClothingItem.owner_id == user_id,
            ClothingItem.is_active == True
        ).all()
        
        self.item_id_map = {item.id: idx for idx, item in enumerate(user_clothing)}
        self.reverse_item_map = {idx: item.id for idx, item in enumerate(user_clothing)}
    
    def extract_context_features(
        self,
        weather: Optional[str] = None,
        temperature: Optional[float] = None,
        occasion: Optional[str] = None,
        style: Optional[str] = None
    ) -> np.ndarray:
        """
        提取上下文特征向量
        
        Args:
            weather: 天气条件
            temperature: 温度
            occasion: 场合
            style: 风格
        
        Returns:
            上下文特征向量 [20维]
        """
        features = np.zeros(20, dtype=np.float32)
        
        # 天气特征 (0-3)
        weather_map = {
            "sunny": [1, 0, 0, 0],
            "rainy": [0, 1, 0, 0],
            "cloudy": [0, 0, 1, 0],
            "snowy": [0, 0, 0, 1]
        }
        if weather:
            weather_lower = weather.lower()
            for key, vec in weather_map.items():
                if key in weather_lower or (key == "sunny" and ("晴" in weather_lower or "晴天" in weather_lower)):
                    features[0:4] = vec
                    break
                elif key == "rainy" and ("雨" in weather_lower or "雨天" in weather_lower):
                    features[0:4] = vec
                    break
                elif key == "cloudy" and ("云" in weather_lower or "阴" in weather_lower or "多云" in weather_lower):
                    features[0:4] = vec
                    break
                elif key == "snowy" and ("雪" in weather_lower or "雪天" in weather_lower):
                    features[0:4] = vec
                    break
        
        # 温度特征 (4-7) - 归一化到0-1
        if temperature is not None:
            # 将温度映射到0-1范围（假设-10到40度）
            normalized_temp = max(0.0, min(1.0, (temperature + 10) / 50.0))
            features[4] = normalized_temp
            # 温度区间特征
            if temperature < 10:
                features[5] = 1.0  # 寒冷
            elif temperature < 20:
                features[6] = 1.0  # 凉爽
            else:
                features[7] = 1.0  # 温暖
        
        # 场合特征 (8-15)
        occasion_map = {
            "工作": 8, "商务": 9, "正式活动": 10,
            "休闲": 11, "聚会": 12, "约会": 13,
            "旅行": 14, "运动": 15
        }
        if occasion:
            for key, idx in occasion_map.items():
                if key in occasion:
                    features[idx] = 1.0
                    break
        
        # 风格特征 (16-19)
        style_map = {
            "休闲": 16, "正式": 17, "运动": 18, "浪漫": 19
        }
        if style:
            for key, idx in style_map.items():
                if key in style:
                    features[idx] = 1.0
                    break
        
        return features
    
    def extract_item_features(self, item) -> Dict:
        """
        提取物品特征
        
        Args:
            item: ClothingItem对象
        
        Returns:
            物品特征字典
        """
        # 类别特征
        category_map = {
            "top": 0, "bottom": 1, "dress": 2,
            "outerwear": 3, "shoes": 4, "accessories": 5
        }
        category_idx = category_map.get(item.category, 0)
        
        # 颜色特征（简化，实际可以使用更复杂的编码）
        color_map = {
            "black": 0, "white": 1, "red": 2, "blue": 3,
            "green": 4, "yellow": 5, "pink": 6, "gray": 7
        }
        color_idx = color_map.get(item.color, 0) if item.color else 0
        
        return {
            'category': category_idx,
            'color': color_idx,
            'has_pattern': 1 if item.pattern and item.pattern != "solid" else 0
        }
    
    def train_model(
        self,
        db: Session,
        user_id: int,
        epochs: int = 50,
        batch_size: int = 32,
        learning_rate: float = 0.001
    ):
        """
        训练推荐模型
        
        Args:
            db: 数据库会话
            user_id: 用户ID
            epochs: 训练轮数
            batch_size: 批次大小
            learning_rate: 学习率
        """
        from ..models.clothing import ClothingItem, RecommendationFeedback
        from ..models.user import User
        
        print(f"开始训练推荐模型，用户ID: {user_id}")
        
        # 构建ID映射
        self.build_id_mappings(db, user_id)
        
        num_users = len(self.user_id_map)
        num_items = len(self.item_id_map)
        
        if num_items == 0:
            print("用户没有服装，无法训练模型")
            return
        
        # 初始化模型
        self.model = DeepRecommendationModel(
            num_users=num_users,
            num_items=num_items,
            embedding_dim=64,
            hidden_dims=[128, 64, 32],
            num_context_features=20,
            dropout=0.3
        ).to(self.device)
        
        # 准备训练数据
        training_data = self._prepare_training_data(db, user_id)
        
        if len(training_data) == 0:
            print("没有足够的训练数据，使用冷启动策略")
            # 可以保存一个未训练的模型用于冷启动
            return
        
        # 划分训练集和验证集
        split_idx = int(len(training_data) * 0.8)
        if split_idx == 0:
            split_idx = len(training_data)
        train_data = training_data[:split_idx]
        val_data = training_data[split_idx:] if split_idx < len(training_data) else []
        
        # 优化器和损失函数
        optimizer = torch.optim.Adam(self.model.parameters(), lr=learning_rate)
        criterion = nn.MSELoss()
        
        # 训练循环
        best_val_loss = float('inf')
        patience = 10
        patience_counter = 0
        
        for epoch in range(epochs):
            self.model.train()
            train_loss = 0.0
            
            # 随机打乱训练数据
            np.random.shuffle(train_data)
            
            # 批次训练
            for i in range(0, len(train_data), batch_size):
                batch = train_data[i:i+batch_size]
                
                if len(batch) == 0:
                    continue
                
                # 准备批次数据
                user_ids = torch.LongTensor([d['user_id'] for d in batch]).to(self.device)
                item_ids = torch.LongTensor([d['item_id'] for d in batch]).to(self.device)
                context_features = torch.FloatTensor([d['context'] for d in batch]).to(self.device)
                ratings = torch.FloatTensor([d['rating'] for d in batch]).to(self.device)
                
                # 前向传播
                outputs = self.model(user_ids, item_ids, context_features)
                predicted_ratings = outputs['rating']
                
                # 计算损失
                loss = criterion(predicted_ratings, ratings)
                
                # 反向传播
                optimizer.zero_grad()
                loss.backward()
                optimizer.step()
                
                train_loss += loss.item()
            
            # 验证
            val_loss = 0.0
            if len(val_data) > 0:
                self.model.eval()
                with torch.no_grad():
                    for data in val_data:
                        user_id_tensor = torch.LongTensor([data['user_id']]).to(self.device)
                        item_id_tensor = torch.LongTensor([data['item_id']]).to(self.device)
                        context_tensor = torch.FloatTensor([data['context']]).to(self.device)
                        rating_tensor = torch.FloatTensor([data['rating']]).to(self.device)
                        
                        outputs = self.model(user_id_tensor, item_id_tensor, context_tensor)
                        loss = criterion(outputs['rating'], rating_tensor)
                        val_loss += loss.item()
            
            avg_train_loss = train_loss / max(1, len(train_data) // batch_size)
            avg_val_loss = val_loss / len(val_data) if len(val_data) > 0 else float('inf')
            
            print(f"Epoch {epoch+1}/{epochs} - Train Loss: {avg_train_loss:.4f}, Val Loss: {avg_val_loss:.4f}")
            
            # 早停机制
            if len(val_data) > 0:
                if avg_val_loss < best_val_loss:
                    best_val_loss = avg_val_loss
                    patience_counter = 0
                    # 保存最佳模型
                    self.save_model()
                else:
                    patience_counter += 1
                    if patience_counter >= patience:
                        print(f"早停于第 {epoch+1} 轮")
                        break
            else:
                # 没有验证集，直接保存
                if epoch == 0 or (epoch + 1) % 10 == 0:
                    self.save_model()
        
        # 最终保存
        self.save_model()
        print("模型训练完成")
    
    def _prepare_training_data(self, db: Session, user_id: int) -> List[Dict]:
        """
        准备训练数据
        
        Args:
            db: 数据库会话
            user_id: 用户ID
        
        Returns:
            训练数据列表
        """
        from ..models.clothing import RecommendationFeedback, ClothingItem
        
        training_data = []
        
        # 从用户反馈中获取训练数据
        feedbacks = db.query(RecommendationFeedback).filter(
            RecommendationFeedback.user_id == user_id
        ).all()
        
        for feedback in feedbacks:
            # 解析outfit_signature获取物品ID
            try:
                item_ids = [int(id_str) for id_str in feedback.outfit_signature.split(",") if id_str.isdigit()]
                
                # 为每个物品创建训练样本
                for item_id in item_ids:
                    if item_id not in self.item_id_map:
                        continue
                    
                    # 评分：喜欢=1.0，不喜欢=0.0
                    rating = 1.0 if feedback.is_liked else 0.0
                    
                    # 提取上下文特征（从反馈中获取或使用默认值）
                    # 这里简化处理，实际应该从推荐历史中获取
                    context = self.extract_context_features()
                    
                    training_data.append({
                        'user_id': self.user_id_map[user_id],
                        'item_id': self.item_id_map[item_id],
                        'context': context,
                        'rating': rating
                    })
            except:
                continue
        
        # 如果没有反馈数据，使用冷启动数据（基于用户服装的默认评分）
        if len(training_data) == 0:
            user_clothing = db.query(ClothingItem).filter(
                ClothingItem.owner_id == user_id,
                ClothingItem.is_active == True
            ).all()
            
            for item in user_clothing:
                if item.id not in self.item_id_map:
                    continue
                
                # 默认评分0.5（中性）
                training_data.append({
                    'user_id': self.user_id_map[user_id],
                    'item_id': self.item_id_map[item.id],
                    'context': self.extract_context_features(),
                    'rating': 0.5
                })
        
        return training_data
    
    def predict(
        self,
        user_id: int,
        item_ids: List[int],
        context_features: np.ndarray
    ) -> List[Dict]:
        """
        预测推荐分数
        
        Args:
            user_id: 用户ID
            item_ids: 物品ID列表
            context_features: 上下文特征
        
        Returns:
            预测结果列表，包含评分、兼容性、风格匹配度
        """
        if self.model is None:
            # 如果模型未加载，返回默认分数
            return [{'rating': 0.5, 'compatibility': 0.5, 'style_match': 0.5} for _ in item_ids]
        
        self.model.eval()
        
        # 检查ID映射
        if user_id not in self.user_id_map:
            return [{'rating': 0.5, 'compatibility': 0.5, 'style_match': 0.5} for _ in item_ids]
        
        user_idx = self.user_id_map[user_id]
        results = []
        
        with torch.no_grad():
            for item_id in item_ids:
                if item_id not in self.item_id_map:
                    results.append({'rating': 0.5, 'compatibility': 0.5, 'style_match': 0.5})
                    continue
                
                item_idx = self.item_id_map[item_id]
                
                # 准备输入
                user_tensor = torch.LongTensor([user_idx]).to(self.device)
                item_tensor = torch.LongTensor([item_idx]).to(self.device)
                context_tensor = torch.FloatTensor([context_features]).to(self.device)
                
                # 预测
                outputs = self.model(user_tensor, item_tensor, context_tensor)
                
                results.append({
                    'rating': outputs['rating'].cpu().item(),
                    'compatibility': outputs['compatibility'].cpu().item(),
                    'style_match': outputs['style_match'].cpu().item()
                })
        
        return results
    
    def get_recommendations(
        self,
        db: Session,
        user_id: int,
        weather: Optional[str] = None,
        temperature: Optional[float] = None,
        occasion: Optional[str] = None,
        style: Optional[str] = None,
        top_k: int = 10
    ) -> List[Dict]:
        """
        获取推荐结果
        
        Args:
            db: 数据库会话
            user_id: 用户ID
            weather: 天气
            temperature: 温度
            occasion: 场合
            style: 风格
            top_k: 返回前K个推荐
        
        Returns:
            推荐结果列表
        """
        from ..models.clothing import ClothingItem
        
        # 构建ID映射（如果还没有）
        if not self.user_id_map:
            self.build_id_mappings(db, user_id)
        
        # 获取用户服装
        user_clothing = db.query(ClothingItem).filter(
            ClothingItem.owner_id == user_id,
            ClothingItem.is_active == True
        ).all()
        
        if len(user_clothing) == 0:
            return []
        
        # 提取上下文特征
        context_features = self.extract_context_features(
            weather=weather,
            temperature=temperature,
            occasion=occasion,
            style=style
        )
        
        # 获取所有物品ID
        item_ids = [item.id for item in user_clothing]
        
        # 预测分数
        predictions = self.predict(user_id, item_ids, context_features)
        
        # 组合结果并排序
        results = []
        for item, pred in zip(user_clothing, predictions):
            # 综合分数 = 评分 * 0.5 + 兼容性 * 0.3 + 风格匹配 * 0.2
            final_score = (
                pred['rating'] * 0.5 +
                pred['compatibility'] * 0.3 +
                pred['style_match'] * 0.2
            )
            
            results.append({
                'item': item,
                'score': final_score,
                'rating': pred['rating'],
                'compatibility': pred['compatibility'],
                'style_match': pred['style_match']
            })
        
        # 按分数排序
        results.sort(key=lambda x: x['score'], reverse=True)
        
        # 返回前K个
        return results[:top_k]
    
    def save_model(self):
        """保存模型和元数据"""
        if self.model is None:
            return
        
        # 保存模型
        torch.save({
            'model_state_dict': self.model.state_dict(),
            'model_config': {
                'num_users': self.model.user_embedding.num_embeddings,
                'num_items': self.model.item_embedding.num_embeddings,
                'embedding_dim': self.model.embedding_dim,
            }
        }, self.model_path)
        
        # 保存元数据
        metadata = {
            'user_id_map': self.user_id_map,
            'item_id_map': self.item_id_map,
            'reverse_user_map': self.reverse_user_map,
            'reverse_item_map': self.reverse_item_map
        }
        
        with open(self.metadata_path, 'wb') as f:
            pickle.dump(metadata, f)
        
        print(f"模型已保存到: {self.model_path}")
    
    def load_model(self):
        """加载模型和元数据"""
        try:
            # 加载元数据
            with open(self.metadata_path, 'rb') as f:
                metadata = pickle.load(f)
            
            self.user_id_map = metadata['user_id_map']
            self.item_id_map = metadata['item_id_map']
            self.reverse_user_map = metadata['reverse_user_map']
            self.reverse_item_map = metadata['reverse_item_map']
            
            # 加载模型
            checkpoint = torch.load(self.model_path, map_location=self.device)
            model_config = checkpoint['model_config']
            
            self.model = DeepRecommendationModel(
                num_users=model_config['num_users'],
                num_items=model_config['num_items'],
                embedding_dim=model_config['embedding_dim'],
                hidden_dims=[128, 64, 32],
                num_context_features=20,
                dropout=0.3
            ).to(self.device)
            
            self.model.load_state_dict(checkpoint['model_state_dict'])
            self.model.eval()
            
            print(f"模型已从 {self.model_path} 加载")
        except Exception as e:
            print(f"加载模型失败: {e}")
            self.model = None




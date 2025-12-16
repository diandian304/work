"""
Neo4j知识图谱服务
"""
from neo4j import GraphDatabase
from typing import List, Dict, Any
from ..config import settings

class Neo4jService:
    """Neo4j服务类"""
    
    def __init__(self):
        """初始化Neo4j连接"""
        self.driver = GraphDatabase.driver(
            settings.NEO4J_URI,
            auth=(settings.NEO4J_USER, settings.NEO4J_PASSWORD)
        )
    
    def close(self):
        """关闭连接"""
        self.driver.close()
    
    def execute_query(self, query: str, parameters: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """
        执行Cypher查询
        
        Args:
            query: Cypher查询语句
            parameters: 查询参数
            
        Returns:
            List[Dict]: 查询结果
        """
        with self.driver.session() as session:
            result = session.run(query, parameters or {})
            return [record.data() for record in result]
    
    def create_clothing_node(self, clothing_data: Dict[str, Any]) -> str:
        """
        创建服装节点
        
        Args:
            clothing_data: 服装数据
            
        Returns:
            str: 节点ID
        """
        query = """
        CREATE (c:Clothing {
            id: $id,
            name: $name,
            category: $category,
            subcategory: $subcategory,
            color: $color,
            pattern: $pattern,
            material: $material,
            style: $style
        })
        RETURN c.id as id
        """
        
        result = self.execute_query(query, clothing_data)
        return result[0]["id"] if result else None
    
    def create_style_node(self, style_data: Dict[str, Any]) -> str:
        """
        创建风格节点
        
        Args:
            style_data: 风格数据
            
        Returns:
            str: 节点ID
        """
        query = """
        CREATE (s:Style {
            name: $name,
            description: $description,
            characteristics: $characteristics
        })
        RETURN s.name as name
        """
        
        result = self.execute_query(query, style_data)
        return result[0]["name"] if result else None
    
    def create_occasion_node(self, occasion_data: Dict[str, Any]) -> str:
        """
        创建场合节点
        
        Args:
            occasion_data: 场合数据
            
        Returns:
            str: 节点ID
        """
        query = """
        CREATE (o:Occasion {
            name: $name,
            description: $description,
            formality_level: $formality_level
        })
        RETURN o.name as name
        """
        
        result = self.execute_query(query, occasion_data)
        return result[0]["name"] if result else None
    
    def create_weather_node(self, weather_data: Dict[str, Any]) -> str:
        """
        创建天气节点
        
        Args:
            weather_data: 天气数据
            
        Returns:
            str: 节点ID
        """
        query = """
        CREATE (w:Weather {
            condition: $condition,
            temperature_min: $temperature_min,
            temperature_max: $temperature_max,
            season: $season
        })
        RETURN w.condition as condition
        """
        
        result = self.execute_query(query, weather_data)
        return result[0]["condition"] if result else None
    
    def create_compatibility_relationship(self, item1_id: str, item2_id: str, compatibility_score: float):
        """
        创建服装兼容性关系
        
        Args:
            item1_id: 服装1的ID
            item2_id: 服装2的ID
            compatibility_score: 兼容性评分
        """
        query = """
        MATCH (c1:Clothing {id: $item1_id})
        MATCH (c2:Clothing {id: $item2_id})
        CREATE (c1)-[r:COMPATIBLE_WITH {score: $score}]->(c2)
        """
        
        self.execute_query(query, {
            "item1_id": item1_id,
            "item2_id": item2_id,
            "score": compatibility_score
        })
    
    def create_suitable_for_relationship(self, clothing_id: str, occasion_name: str, suitability_score: float):
        """
        创建服装适合场合关系
        
        Args:
            clothing_id: 服装ID
            occasion_name: 场合名称
            suitability_score: 适合度评分
        """
        query = """
        MATCH (c:Clothing {id: $clothing_id})
        MATCH (o:Occasion {name: $occasion_name})
        CREATE (c)-[r:SUITABLE_FOR {score: $score}]->(o)
        """
        
        self.execute_query(query, {
            "clothing_id": clothing_id,
            "occasion_name": occasion_name,
            "score": suitability_score
        })
    
    def create_weather_suitable_relationship(self, clothing_id: str, weather_condition: str, suitability_score: float):
        """
        创建服装适合天气关系
        
        Args:
            clothing_id: 服装ID
            weather_condition: 天气条件
            suitability_score: 适合度评分
        """
        query = """
        MATCH (c:Clothing {id: $clothing_id})
        MATCH (w:Weather {condition: $weather_condition})
        CREATE (c)-[r:SUITABLE_FOR_WEATHER {score: $score}]->(w)
        """
        
        self.execute_query(query, {
            "clothing_id": clothing_id,
            "weather_condition": weather_condition,
            "score": suitability_score
        })
    
    def get_recommendations_by_weather(self, weather_condition: str, temperature: float) -> List[Dict[str, Any]]:
        """
        根据天气获取推荐
        
        Args:
            weather_condition: 天气条件
            temperature: 温度
            
        Returns:
            List[Dict]: 推荐结果
        """
        query = """
        MATCH (c:Clothing)-[r:SUITABLE_FOR_WEATHER]->(w:Weather)
        WHERE w.condition = $weather_condition 
        AND w.temperature_min <= $temperature 
        AND w.temperature_max >= $temperature
        RETURN c, r.score as suitability_score
        ORDER BY suitability_score DESC
        LIMIT 10
        """
        
        return self.execute_query(query, {
            "weather_condition": weather_condition,
            "temperature": temperature
        })
    
    def get_recommendations_by_occasion(self, occasion_name: str) -> List[Dict[str, Any]]:
        """
        根据场合获取推荐
        
        Args:
            occasion_name: 场合名称
            
        Returns:
            List[Dict]: 推荐结果
        """
        query = """
        MATCH (c:Clothing)-[r:SUITABLE_FOR]->(o:Occasion)
        WHERE o.name = $occasion_name
        RETURN c, r.score as suitability_score
        ORDER BY suitability_score DESC
        LIMIT 10
        """
        
        return self.execute_query(query, {"occasion_name": occasion_name})
    
    def get_compatible_items(self, clothing_id: str) -> List[Dict[str, Any]]:
        """
        获取兼容的服装
        
        Args:
            clothing_id: 服装ID
            
        Returns:
            List[Dict]: 兼容的服装列表
        """
        query = """
        MATCH (c1:Clothing {id: $clothing_id})-[r:COMPATIBLE_WITH]->(c2:Clothing)
        RETURN c2, r.score as compatibility_score
        ORDER BY compatibility_score DESC
        LIMIT 10
        """
        
        return self.execute_query(query, {"clothing_id": clothing_id})
    
    def get_style_recommendations(self, style_name: str) -> List[Dict[str, Any]]:
        """
        根据风格获取推荐
        
        Args:
            style_name: 风格名称
            
        Returns:
            List[Dict]: 推荐结果
        """
        query = """
        MATCH (c:Clothing)-[r:HAS_STYLE]->(s:Style)
        WHERE s.name = $style_name
        RETURN c, r.confidence as style_confidence
        ORDER BY style_confidence DESC
        LIMIT 10
        """
        
        return self.execute_query(query, {"style_name": style_name})
    
    def get_body_shape_recommendations(self, body_shape: str) -> List[Dict[str, Any]]:
        """
        根据体型获取推荐
        
        Args:
            body_shape: 体型类型
            
        Returns:
            List[Dict]: 推荐结果
        """
        query = """
        MATCH (bs:BodyShape {type: $body_shape})-[r:RECOMMENDS]->(ct:ClothingType)
        RETURN ct, r.score as suitability_score
        ORDER BY suitability_score DESC
        LIMIT 10
        """
        
        return self.execute_query(query, {"body_shape": body_shape})
    
    def get_color_combinations(self, base_color: str) -> List[Dict[str, Any]]:
        """
        获取颜色搭配建议
        
        Args:
            base_color: 基础颜色
            
        Returns:
            List[Dict]: 搭配颜色列表
        """
        query = """
        MATCH (c1:Color {name: $base_color})-[r:COMBINES_WITH]->(c2:Color)
        RETURN c2, r.score as compatibility_score
        ORDER BY compatibility_score DESC
        LIMIT 8
        """
        
        return self.execute_query(query, {"base_color": base_color})
    
    def get_style_guidelines(self, style: str) -> List[Dict[str, Any]]:
        """
        获取风格指导原则
        
        Args:
            style: 风格名称
            
        Returns:
            List[Dict]: 指导原则列表
        """
        query = """
        MATCH (s:Style {name: $style})-[:USES_COLOR]->(c:Color)
        RETURN c, s.philosophy as philosophy, s.characteristics as characteristics
        ORDER BY c.name
        """
        
        return self.execute_query(query, {"style": style})
    
    def get_occasion_requirements(self, occasion: str) -> List[Dict[str, Any]]:
        """
        获取场合着装要求
        
        Args:
            occasion: 场合名称
            
        Returns:
            List[Dict]: 要求列表
        """
        query = """
        MATCH (o:Occasion {name: $occasion})-[r:REQUIRES]->(ct:ClothingType)
        RETURN ct, r.score as importance_score
        ORDER BY importance_score DESC
        """
        
        return self.execute_query(query, {"occasion": occasion})
    
    def get_fabric_recommendations(self, season: str, occasion: str) -> List[Dict[str, Any]]:
        """
        根据季节和场合获取面料推荐
        
        Args:
            season: 季节
            occasion: 场合
            
        Returns:
            List[Dict]: 面料推荐列表
        """
        query = """
        MATCH (s:Season {name: $season})-[r1:SUITABLE_FOR]->(f:Fabric)
        MATCH (o:Occasion {name: $occasion})-[r2:REQUIRES]->(ct:ClothingType)
        WHERE f.formality = ct.formality OR f.formality = 'all'
        RETURN f, r1.score + r2.score as total_score
        ORDER BY total_score DESC
        LIMIT 10
        """
        
        return self.execute_query(query, {"season": season, "occasion": occasion})
    
    def get_outfit_formulas(self, occasion: str, style: str) -> List[Dict[str, Any]]:
        """
        获取搭配公式
        
        Args:
            occasion: 场合
            style: 风格
            
        Returns:
            List[Dict]: 搭配公式列表
        """
        query = """
        MATCH (of:OutfitFormula)
        WHERE of.occasion = $occasion AND of.style = $style
        RETURN of
        ORDER BY of.popularity DESC
        LIMIT 5
        """
        
        return self.execute_query(query, {"occasion": occasion, "style": style})
    
    def get_accessory_recommendations(self, clothing_type: str, style: str) -> List[Dict[str, Any]]:
        """
        获取配饰推荐
        
        Args:
            clothing_type: 服装类型
            style: 风格
            
        Returns:
            List[Dict]: 配饰推荐列表
        """
        query = """
        MATCH (ct:ClothingType {name: $clothing_type})
        MATCH (a:Accessory)
        WHERE a.occasions CONTAINS 'all' OR a.occasions CONTAINS $style
        RETURN a, 0.8 as compatibility_score
        ORDER BY compatibility_score DESC
        LIMIT 8
        """
        
        return self.execute_query(query, {"clothing_type": clothing_type, "style": style})
    
    def search_by_keywords(self, keywords: List[str]) -> List[Dict[str, Any]]:
        """
        根据关键词搜索
        
        Args:
            keywords: 关键词列表
            
        Returns:
            List[Dict]: 搜索结果
        """
        query = """
        MATCH (n)
        WHERE ANY(keyword IN $keywords WHERE 
            n.name CONTAINS keyword OR 
            n.chinese_name CONTAINS keyword OR
            n.description CONTAINS keyword OR
            n.characteristics CONTAINS keyword
        )
        RETURN n, 0.8 as relevance_score
        ORDER BY relevance_score DESC
        LIMIT 15
        """
        
        return self.execute_query(query, {"keywords": keywords})
    
    def get_comprehensive_recommendation(self, 
                                       body_shape: str = None,
                                       occasion: str = None,
                                       weather: str = None,
                                       temperature: int = None,
                                       style: str = None,
                                       season: str = None) -> List[Dict[str, Any]]:
        """
        获取综合推荐
        
        Args:
            body_shape: 体型
            occasion: 场合
            weather: 天气
            temperature: 温度
            style: 风格
            season: 季节
            
        Returns:
            List[Dict]: 综合推荐结果
        """
        conditions = []
        parameters = {}
        
        if body_shape:
            conditions.append("(bs:BodyShape {type: $body_shape})-[:RECOMMENDS]->(ct:ClothingType)")
            parameters["body_shape"] = body_shape
        
        if occasion:
            conditions.append("(o:Occasion {name: $occasion})-[:REQUIRES]->(ct:ClothingType)")
            parameters["occasion"] = occasion
        
        if weather:
            conditions.append("(w:Weather {condition: $weather})-[:RECOMMENDS_FABRIC]->(f:Fabric)")
            parameters["weather"] = weather
        
        if temperature:
            conditions.append("w.temperature_range[0] <= $temperature AND w.temperature_range[1] >= $temperature")
            parameters["temperature"] = temperature
        
        if style:
            conditions.append("(s:Style {name: $style})-[:USES_COLOR]->(c:Color)")
            parameters["style"] = style
        
        if season:
            conditions.append("(se:Season {name: $season})-[:SUITABLE_FOR]->(ct:ClothingType)")
            parameters["season"] = season
        
        if not conditions:
            return []
        
        # 构建查询
        query = f"""
        MATCH {', '.join(conditions)}
        WITH ct, 
             COALESCE(bs.score, 0) + 
             COALESCE(o.score, 0) + 
             COALESCE(w.score, 0) + 
             COALESCE(s.score, 0) + 
             COALESCE(se.score, 0) as total_score
        RETURN ct, total_score
        ORDER BY total_score DESC
        LIMIT 10
        """
        
        return self.execute_query(query, parameters)
    
    def initialize_knowledge_graph(self):
        """初始化知识图谱数据"""
        # 创建基础节点和关系
        self._create_basic_nodes()
        self._create_basic_relationships()
    
    def _create_basic_nodes(self):
        """创建基础节点"""
        # 创建风格节点
        styles = [
            {"name": "casual", "description": "休闲风格", "characteristics": ["comfortable", "relaxed", "everyday"]},
            {"name": "formal", "description": "正式风格", "characteristics": ["elegant", "professional", "sophisticated"]},
            {"name": "sporty", "description": "运动风格", "characteristics": ["athletic", "dynamic", "functional"]},
            {"name": "romantic", "description": "浪漫风格", "characteristics": ["feminine", "soft", "delicate"]},
            {"name": "minimalist", "description": "极简风格", "characteristics": ["simple", "clean", "understated"]}
        ]
        
        for style in styles:
            self.create_style_node(style)
        
        # 创建场合节点
        occasions = [
            {"name": "work", "description": "工作场合", "formality_level": "professional"},
            {"name": "party", "description": "聚会场合", "formality_level": "semi-formal"},
            {"name": "date", "description": "约会场合", "formality_level": "casual"},
            {"name": "travel", "description": "旅行场合", "formality_level": "casual"},
            {"name": "formal_event", "description": "正式活动", "formality_level": "formal"}
        ]
        
        for occasion in occasions:
            self.create_occasion_node(occasion)
        
        # 创建天气节点
        weathers = [
            {"condition": "sunny", "temperature_min": 20, "temperature_max": 35, "season": "summer"},
            {"condition": "rainy", "temperature_min": 10, "temperature_max": 25, "season": "spring"},
            {"condition": "snowy", "temperature_min": -10, "temperature_max": 5, "season": "winter"},
            {"condition": "cloudy", "temperature_min": 15, "temperature_max": 25, "season": "autumn"}
        ]
        
        for weather in weathers:
            self.create_weather_node(weather)
    
    def _create_basic_relationships(self):
        """创建基础关系"""
        # 这里可以添加一些基础的服装搭配规则
        pass

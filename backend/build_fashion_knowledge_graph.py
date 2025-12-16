"""
基于穿搭规则.txt构建完整的时尚知识图谱
"""
from neo4j import GraphDatabase
from typing import List, Dict, Any
import json

class FashionKnowledgeGraphBuilder:
    def __init__(self, uri: str, username: str, password: str):
        self.driver = GraphDatabase.driver(uri, auth=(username, password))
    
    def close(self):
        self.driver.close()
    
    def execute_query(self, query: str, parameters: Dict[str, Any] = None):
        """执行Cypher查询"""
        with self.driver.session() as session:
            result = session.run(query, parameters or {})
            return [record.data() for record in result]
    
    def clear_database(self):
        """清空数据库"""
        query = "MATCH (n) DETACH DELETE n"
        self.execute_query(query)
        print("数据库已清空")
    
    def build_knowledge_graph(self):
        """构建完整的知识图谱"""
        print("开始构建时尚知识图谱...")
        
        # 清空现有数据
        self.clear_database()
        
        # 创建节点
        self.create_body_shape_nodes()
        self.create_color_nodes()
        self.create_fabric_nodes()
        self.create_clothing_type_nodes()
        self.create_style_nodes()
        self.create_occasion_nodes()
        self.create_weather_nodes()
        self.create_season_nodes()
        self.create_accessory_nodes()
        self.create_guideline_nodes()
        self.create_outfit_formula_nodes()
        
        # 创建关系
        self.create_body_shape_relationships()
        self.create_color_relationships()
        self.create_fabric_relationships()
        self.create_style_relationships()
        self.create_occasion_relationships()
        self.create_weather_relationships()
        self.create_season_relationships()
        self.create_accessory_relationships()
        self.create_guideline_relationships()
        self.create_outfit_formula_relationships()
        
        print("知识图谱构建完成！")
    
    def create_body_shape_nodes(self):
        """创建体型节点"""
        body_shapes = [
            {
                "type": "pear_shape",
                "name": "梨形身材",
                "characteristics": ["肩窄", "腰细", "臀部和腿部较为丰满"],
                "strategy": "上繁下简，上亮下暗",
                "recommended_items": ["泡泡袖上衣", "垫肩上衣", "荷叶边上衣", "深色直筒裤", "A字裙"],
                "avoid_items": ["低腰裤", "紧包臀裙子", "臀部口袋装饰复杂下装"]
            },
            {
                "type": "apple_shape", 
                "name": "苹果形身材",
                "characteristics": ["四肢相对纤细", "脂肪多集中于腹部和腰部", "腰线不明显"],
                "strategy": "制造腰线，凸显四肢",
                "recommended_items": ["V领上衣", "U领上衣", "有腰线剪裁连衣裙", "直筒裤", "微喇裤"],
                "avoid_items": ["紧身包臀针织衫", "腹部复杂装饰衣物"]
            },
            {
                "type": "hourglass_shape",
                "name": "沙漏形身材", 
                "characteristics": ["胸部和臀部比例协调", "腰身纤细", "曲线感最强"],
                "strategy": "突出优势，顺其自然",
                "recommended_items": ["收腰连衣裙", "短款上装", "高腰下装", "柔软垂感面料"],
                "avoid_items": ["过于宽大H型连衣裙", "无腰线上衣"]
            },
            {
                "type": "rectangle_shape",
                "name": "矩形身材",
                "characteristics": ["胸、腰、臀宽度接近", "曲线不明显"],
                "strategy": "创造曲线，增加起伏",
                "recommended_items": ["荷叶边上衣", "泡泡袖上衣", "A字裙", "百褶裙", "腰带"],
                "avoid_items": ["上下一样宽紧身搭配"]
            },
            {
                "type": "inverted_triangle_shape",
                "name": "倒三角形身材",
                "characteristics": ["肩宽或胸部丰满", "超过臀部宽度", "通常腿部纤细"],
                "strategy": "平衡上下，聚焦下半身",
                "recommended_items": ["深色V领上衣", "A字版型下装", "亮色下装", "格子印花下装"],
                "avoid_items": ["一字领", "复杂领部装饰", "垫肩设计"]
            }
        ]
        
        for shape in body_shapes:
            query = """
            CREATE (bs:BodyShape {
                type: $type,
                name: $name,
                characteristics: $characteristics,
                strategy: $strategy,
                recommended_items: $recommended_items,
                avoid_items: $avoid_items
            })
            """
            self.execute_query(query, shape)
        
        print("体型节点创建完成")
    
    def create_color_nodes(self):
        """创建颜色节点"""
        colors = [
            # 基础色系
            {"name": "white", "chinese_name": "白色", "category": "basic", "temperature": "neutral", "suitability": ["all_seasons", "all_occasions"]},
            {"name": "black", "chinese_name": "黑色", "category": "basic", "temperature": "neutral", "suitability": ["all_seasons", "all_occasions"]},
            {"name": "gray", "chinese_name": "灰色", "category": "basic", "temperature": "neutral", "suitability": ["all_seasons", "all_occasions"]},
            {"name": "navy_blue", "chinese_name": "海军蓝", "category": "basic", "temperature": "cool", "suitability": ["all_seasons", "business", "casual"]},
            {"name": "beige", "chinese_name": "米色", "category": "basic", "temperature": "warm", "suitability": ["spring", "autumn", "casual", "business"]},
            {"name": "camel", "chinese_name": "驼色", "category": "basic", "temperature": "warm", "suitability": ["autumn", "winter", "business", "casual"]},
            
            # 点缀色系
            {"name": "red", "chinese_name": "红色", "category": "accent", "temperature": "warm", "suitability": ["party", "date", "special_occasion"]},
            {"name": "blue", "chinese_name": "蓝色", "category": "accent", "temperature": "cool", "suitability": ["business", "casual", "summer"]},
            {"name": "green", "chinese_name": "绿色", "category": "accent", "temperature": "neutral", "suitability": ["spring", "summer", "casual"]},
            {"name": "yellow", "chinese_name": "黄色", "category": "accent", "temperature": "warm", "suitability": ["spring", "summer", "casual"]},
            {"name": "pink", "chinese_name": "粉色", "category": "accent", "temperature": "warm", "suitability": ["spring", "summer", "date", "casual"]},
            {"name": "purple", "chinese_name": "紫色", "category": "accent", "temperature": "cool", "suitability": ["party", "special_occasion", "autumn"]}
        ]
        
        for color in colors:
            query = """
            CREATE (c:Color {
                name: $name,
                chinese_name: $chinese_name,
                category: $category,
                temperature: $temperature,
                suitability: $suitability
            })
            """
            self.execute_query(query, color)
        
        print("颜色节点创建完成")
    
    def create_fabric_nodes(self):
        """创建面料节点"""
        fabrics = [
            # 春夏面料
            {"name": "cotton", "chinese_name": "棉", "season": "spring_summer", "characteristics": ["透气", "吸湿", "舒适"], "formality": "casual"},
            {"name": "linen", "chinese_name": "亚麻", "season": "spring_summer", "characteristics": ["透气", "凉爽", "自然"], "formality": "casual"},
            {"name": "silk", "chinese_name": "真丝", "season": "spring_summer", "characteristics": ["光泽", "垂坠", "奢华"], "formality": "formal"},
            {"name": "tencel", "chinese_name": "天丝", "season": "spring_summer", "characteristics": ["透气", "垂坠", "环保"], "formality": "casual"},
            
            # 秋冬面料
            {"name": "wool", "chinese_name": "羊毛", "season": "autumn_winter", "characteristics": ["保暖", "挺括", "品质"], "formality": "business"},
            {"name": "cashmere", "chinese_name": "羊绒", "season": "autumn_winter", "characteristics": ["柔软", "保暖", "奢华"], "formality": "formal"},
            {"name": "corduroy", "chinese_name": "灯芯绒", "season": "autumn_winter", "characteristics": ["温暖", "纹理", "复古"], "formality": "casual"},
            {"name": "denim", "chinese_name": "牛仔布", "season": "all_seasons", "characteristics": ["耐用", "休闲", "经典"], "formality": "casual"},
            
            # 特殊面料
            {"name": "leather", "chinese_name": "皮革", "season": "autumn_winter", "characteristics": ["耐用", "时尚", "个性"], "formality": "casual"},
            {"name": "suede", "chinese_name": "麂皮", "season": "autumn_winter", "characteristics": ["柔软", "质感", "复古"], "formality": "casual"}
        ]
        
        for fabric in fabrics:
            query = """
            CREATE (f:Fabric {
                name: $name,
                chinese_name: $chinese_name,
                season: $season,
                characteristics: $characteristics,
                formality: $formality
            })
            """
            self.execute_query(query, fabric)
        
        print("面料节点创建完成")
    
    def create_clothing_type_nodes(self):
        """创建服装类型节点"""
        clothing_types = [
            # 上装
            {"name": "t_shirt", "chinese_name": "T恤", "category": "top", "formality": "casual", "seasons": ["spring", "summer", "autumn"]},
            {"name": "shirt", "chinese_name": "衬衫", "category": "top", "formality": "business", "seasons": ["spring", "summer", "autumn"]},
            {"name": "blouse", "chinese_name": "女式衬衫", "category": "top", "formality": "business", "seasons": ["spring", "summer", "autumn"]},
            {"name": "sweater", "chinese_name": "毛衣", "category": "top", "formality": "casual", "seasons": ["autumn", "winter"]},
            {"name": "cardigan", "chinese_name": "开衫", "category": "top", "formality": "casual", "seasons": ["spring", "autumn", "winter"]},
            {"name": "blazer", "chinese_name": "西装外套", "category": "outerwear", "formality": "business", "seasons": ["spring", "autumn", "winter"]},
            {"name": "jacket", "chinese_name": "夹克", "category": "outerwear", "formality": "casual", "seasons": ["spring", "autumn", "winter"]},
            {"name": "coat", "chinese_name": "大衣", "category": "outerwear", "formality": "business", "seasons": ["autumn", "winter"]},
            
            # 下装
            {"name": "jeans", "chinese_name": "牛仔裤", "category": "bottom", "formality": "casual", "seasons": ["all_seasons"]},
            {"name": "trousers", "chinese_name": "长裤", "category": "bottom", "formality": "business", "seasons": ["all_seasons"]},
            {"name": "skirt", "chinese_name": "半身裙", "category": "bottom", "formality": "business", "seasons": ["spring", "summer", "autumn"]},
            {"name": "dress", "chinese_name": "连衣裙", "category": "dress", "formality": "business", "seasons": ["spring", "summer", "autumn"]},
            {"name": "shorts", "chinese_name": "短裤", "category": "bottom", "formality": "casual", "seasons": ["spring", "summer"]},
            
            # 鞋履
            {"name": "sneakers", "chinese_name": "运动鞋", "category": "shoes", "formality": "casual", "seasons": ["all_seasons"]},
            {"name": "loafers", "chinese_name": "乐福鞋", "category": "shoes", "formality": "business", "seasons": ["spring", "summer", "autumn"]},
            {"name": "heels", "chinese_name": "高跟鞋", "category": "shoes", "formality": "business", "seasons": ["all_seasons"]},
            {"name": "boots", "chinese_name": "靴子", "category": "shoes", "formality": "casual", "seasons": ["autumn", "winter"]}
        ]
        
        for clothing_type in clothing_types:
            query = """
            CREATE (ct:ClothingType {
                name: $name,
                chinese_name: $chinese_name,
                category: $category,
                formality: $formality,
                seasons: $seasons
            })
            """
            self.execute_query(query, clothing_type)
        
        print("服装类型节点创建完成")
    
    def create_style_nodes(self):
        """创建风格节点"""
        styles = [
            {
                "name": "classic",
                "chinese_name": "经典风格",
                "philosophy": "风格不在于多，而在于精",
                "colors": ["black", "white", "gray", "navy_blue", "beige", "camel"],
                "characteristics": ["elegant", "timeless", "sophisticated", "minimal"],
                "key_items": ["白衬衫", "小黑裙", "风衣", "西装", "珍珠项链"]
            },
            {
                "name": "minimalist",
                "chinese_name": "极简风格",
                "philosophy": "减去所有不必要的，直到本质显露",
                "colors": ["white", "black", "gray", "beige"],
                "characteristics": ["simple", "clean", "architectural", "understated"],
                "key_items": ["白衬衫", "直筒裤", "大衣", "平底鞋"]
            },
            {
                "name": "bohemian",
                "chinese_name": "波西米亚风格",
                "philosophy": "穿衣是一种自我表达与冒险",
                "colors": ["brown", "orange", "olive_green", "deep_blue", "purple"],
                "characteristics": ["romantic", "artistic", "free-spirited", "layered"],
                "key_items": ["印花长裙", "流苏马甲", "麂皮靴", "宽檐帽"]
            },
            {
                "name": "streetwear",
                "chinese_name": "街头潮流风格",
                "philosophy": "我就是潮流",
                "colors": ["black", "white", "bright_colors"],
                "characteristics": ["oversized", "logo_heavy", "youthful", "experimental"],
                "key_items": ["连帽卫衣", "运动鞋", "棒球帽", "工装裤"]
            },
            {
                "name": "business_casual",
                "chinese_name": "商务休闲风格",
                "philosophy": "在保持专业性的同时注入舒适感",
                "colors": ["navy_blue", "gray", "white", "beige"],
                "characteristics": ["professional", "comfortable", "modern", "versatile"],
                "key_items": ["西装外套", "卡其裤", "衬衫", "乐福鞋"]
            }
        ]
        
        for style in styles:
            query = """
            CREATE (s:Style {
                name: $name,
                chinese_name: $chinese_name,
                philosophy: $philosophy,
                colors: $colors,
                characteristics: $characteristics,
                key_items: $key_items
            })
            """
            self.execute_query(query, style)
        
        print("风格节点创建完成")
    
    def create_occasion_nodes(self):
        """创建场合节点"""
        occasions = [
            {
                "name": "business_formal",
                "chinese_name": "商务正装",
                "description": "最严格、最传统的着装规范",
                "formality_level": "formal",
                "requirements": ["成套西装", "正装衬衫", "领带", "牛津鞋"],
                "colors": ["navy_blue", "charcoal_gray", "black", "white"]
            },
            {
                "name": "business_casual",
                "chinese_name": "商务休闲",
                "description": "现代职场的智慧平衡",
                "formality_level": "semi_formal",
                "requirements": ["西装外套", "卡其裤", "衬衫", "乐福鞋"],
                "colors": ["navy_blue", "gray", "beige", "white"]
            },
            {
                "name": "smart_casual",
                "chinese_name": "智能休闲",
                "description": "最考验个人穿搭功力的领域",
                "formality_level": "casual",
                "requirements": ["质感单品", "正式感单品调和", "配饰点缀"],
                "colors": ["neutral_colors", "accent_colors"]
            },
            {
                "name": "casual",
                "chinese_name": "休闲",
                "description": "完全属于个人的放松状态",
                "formality_level": "casual",
                "requirements": ["舒适", "个人风格", "品质基础"],
                "colors": ["all_colors"]
            },
            {
                "name": "party",
                "chinese_name": "聚会",
                "description": "社交场合的时尚表达",
                "formality_level": "semi_formal",
                "requirements": ["时尚感", "个性表达", "配饰"],
                "colors": ["bright_colors", "metallic", "black"]
            },
            {
                "name": "date",
                "chinese_name": "约会",
                "description": "展现个人魅力的场合",
                "formality_level": "casual",
                "requirements": ["优雅", "舒适", "个人风格"],
                "colors": ["romantic_colors", "soft_colors"]
            }
        ]
        
        for occasion in occasions:
            query = """
            CREATE (o:Occasion {
                name: $name,
                chinese_name: $chinese_name,
                description: $description,
                formality_level: $formality_level,
                requirements: $requirements,
                colors: $colors
            })
            """
            self.execute_query(query, occasion)
        
        print("场合节点创建完成")
    
    def create_weather_nodes(self):
        """创建天气节点"""
        weathers = [
            {
                "condition": "sunny",
                "chinese_name": "晴天",
                "temperature_range": [20, 35],
                "seasons": ["spring", "summer"],
                "recommended_fabrics": ["cotton", "linen", "silk"],
                "recommended_colors": ["light_colors", "bright_colors"],
                "clothing_advice": ["轻薄透气", "防晒", "浅色系"]
            },
            {
                "condition": "rainy",
                "chinese_name": "雨天",
                "temperature_range": [10, 25],
                "seasons": ["spring", "autumn"],
                "recommended_fabrics": ["waterproof", "quick_dry"],
                "recommended_colors": ["dark_colors", "neutral_colors"],
                "clothing_advice": ["防水", "防滑", "深色系"]
            },
            {
                "condition": "snowy",
                "chinese_name": "雪天",
                "temperature_range": [-10, 5],
                "seasons": ["winter"],
                "recommended_fabrics": ["wool", "cashmere", "down"],
                "recommended_colors": ["warm_colors", "dark_colors"],
                "clothing_advice": ["保暖", "防滑", "厚实"]
            },
            {
                "condition": "cloudy",
                "chinese_name": "阴天",
                "temperature_range": [15, 25],
                "seasons": ["spring", "autumn"],
                "recommended_fabrics": ["cotton", "wool"],
                "recommended_colors": ["neutral_colors", "muted_colors"],
                "clothing_advice": ["层次搭配", "中性色", "舒适"]
            }
        ]
        
        for weather in weathers:
            query = """
            CREATE (w:Weather {
                condition: $condition,
                chinese_name: $chinese_name,
                temperature_range: $temperature_range,
                seasons: $seasons,
                recommended_fabrics: $recommended_fabrics,
                recommended_colors: $recommended_colors,
                clothing_advice: $clothing_advice
            })
            """
            self.execute_query(query, weather)
        
        print("天气节点创建完成")
    
    def create_season_nodes(self):
        """创建季节节点"""
        seasons = [
            {
                "name": "spring",
                "chinese_name": "春季",
                "temperature_range": [10, 25],
                "characteristics": ["温和", "多雨", "生机"],
                "recommended_colors": ["pastel_colors", "light_colors"],
                "recommended_fabrics": ["cotton", "linen", "light_wool"],
                "key_items": ["风衣", "薄外套", "长袖衬衫", "长裤"]
            },
            {
                "name": "summer",
                "chinese_name": "夏季",
                "temperature_range": [25, 35],
                "characteristics": ["炎热", "阳光", "活力"],
                "recommended_colors": ["bright_colors", "light_colors"],
                "recommended_fabrics": ["cotton", "linen", "silk"],
                "key_items": ["T恤", "短裤", "连衣裙", "凉鞋"]
            },
            {
                "name": "autumn",
                "chinese_name": "秋季",
                "temperature_range": [5, 20],
                "characteristics": ["凉爽", "干燥", "收获"],
                "recommended_colors": ["warm_colors", "earth_tones"],
                "recommended_fabrics": ["wool", "cashmere", "denim"],
                "key_items": ["毛衣", "外套", "长裤", "靴子"]
            },
            {
                "name": "winter",
                "chinese_name": "冬季",
                "temperature_range": [-10, 10],
                "characteristics": ["寒冷", "干燥", "内敛"],
                "recommended_colors": ["dark_colors", "warm_colors"],
                "recommended_fabrics": ["wool", "cashmere", "down"],
                "key_items": ["大衣", "羽绒服", "厚毛衣", "长靴"]
            }
        ]
        
        for season in seasons:
            query = """
            CREATE (s:Season {
                name: $name,
                chinese_name: $chinese_name,
                temperature_range: $temperature_range,
                characteristics: $characteristics,
                recommended_colors: $recommended_colors,
                recommended_fabrics: $recommended_fabrics,
                key_items: $key_items
            })
            """
            self.execute_query(query, season)
        
        print("季节节点创建完成")
    
    def create_accessory_nodes(self):
        """创建配饰节点"""
        accessories = [
            {"name": "belt", "chinese_name": "腰带", "category": "functional", "occasions": ["all"]},
            {"name": "scarf", "chinese_name": "丝巾", "category": "decorative", "occasions": ["business", "casual"]},
            {"name": "handbag", "chinese_name": "手袋", "category": "functional", "occasions": ["all"]},
            {"name": "watch", "chinese_name": "手表", "category": "functional", "occasions": ["business", "formal"]},
            {"name": "necklace", "chinese_name": "项链", "category": "decorative", "occasions": ["party", "date", "casual"]},
            {"name": "earrings", "chinese_name": "耳环", "category": "decorative", "occasions": ["party", "date", "casual"]},
            {"name": "hat", "chinese_name": "帽子", "category": "functional", "occasions": ["casual", "outdoor"]},
            {"name": "shoes", "chinese_name": "鞋履", "category": "functional", "occasions": ["all"]}
        ]
        
        for accessory in accessories:
            query = """
            CREATE (a:Accessory {
                name: $name,
                chinese_name: $chinese_name,
                category: $category,
                occasions: $occasions
            })
            """
            self.execute_query(query, accessory)
        
        print("配饰节点创建完成")
    
    def create_guideline_nodes(self):
        """创建穿搭指导原则节点"""
        guidelines = [
            {
                "principle": "fit_first",
                "chinese_name": "合身是第一要义",
                "description": "合身是穿搭的'1'，其他所有元素都是后面的'0'",
                "importance": "critical",
                "details": ["肩线精准", "袖长合适", "衣长适中", "腰围臀围贴合"]
            },
            {
                "principle": "color_harmony",
                "chinese_name": "色彩搭配艺术",
                "description": "色彩是穿搭中最具感染力的语言",
                "importance": "high",
                "details": ["基础色系为主", "点缀色系为辅", "同色系搭配", "邻近色搭配", "互补色搭配"]
            },
            {
                "principle": "fabric_quality",
                "chinese_name": "材质与面料重要性",
                "description": "面料是服装的'肌肤'，决定观感的贵贱",
                "importance": "high",
                "details": ["季节对应", "质感混搭", "避免廉价感", "投资基础款"]
            },
            {
                "principle": "visual_balance",
                "chinese_name": "构建视觉平衡与比例",
                "description": "通过视觉错觉，塑造更完美的身形",
                "importance": "high",
                "details": ["提高腰线", "上紧下松", "视线引导", "比例掌控"]
            },
            {
                "principle": "occasion_appropriate",
                "chinese_name": "场合适宜性",
                "description": "穿搭必须在职业要求的框架内舞动",
                "importance": "critical",
                "details": ["理解行业潜规则", "尊重场合要求", "专业度体现"]
            }
        ]
        
        for guideline in guidelines:
            query = """
            CREATE (g:Guideline {
                principle: $principle,
                chinese_name: $chinese_name,
                description: $description,
                importance: $importance,
                details: $details
            })
            """
            self.execute_query(query, guideline)
        
        print("指导原则节点创建完成")
    
    def create_outfit_formula_nodes(self):
        """创建搭配公式节点"""
        formulas = [
            {
                "name": "business_formal_formula",
                "chinese_name": "商务正装公式",
                "occasion": "business_formal",
                "style": "classic",
                "formula": "成套西装 + 正装衬衫 + 领带 + 牛津鞋 + 配饰",
                "gender": "male",
                "description": "最严格、最传统的着装规范"
            },
            {
                "name": "business_casual_formula",
                "chinese_name": "商务休闲公式",
                "occasion": "business_casual",
                "style": "business_casual",
                "formula": "西装外套 + 卡其裤 + 衬衫 + 乐福鞋",
                "gender": "unisex",
                "description": "现代职场的智慧平衡"
            },
            {
                "name": "smart_casual_formula",
                "chinese_name": "智能休闲公式",
                "occasion": "smart_casual",
                "style": "minimalist",
                "formula": "质感单品 + 正式感单品调和 + 配饰点缀",
                "gender": "unisex",
                "description": "最考验个人穿搭功力的领域"
            },
            {
                "name": "casual_formula",
                "chinese_name": "休闲公式",
                "occasion": "casual",
                "style": "casual",
                "formula": "基础单品 + 个人风格 + 舒适度",
                "gender": "unisex",
                "description": "完全属于个人的放松状态"
            }
        ]
        
        for formula in formulas:
            query = """
            CREATE (of:OutfitFormula {
                name: $name,
                chinese_name: $chinese_name,
                occasion: $occasion,
                style: $style,
                formula: $formula,
                gender: $gender,
                description: $description
            })
            """
            self.execute_query(query, formula)
        
        print("搭配公式节点创建完成")
    
    def create_body_shape_relationships(self):
        """创建体型相关关系"""
        # 梨形身材推荐关系
        pear_recommendations = [
            ("pear_shape", "blouse", 0.9),
            ("pear_shape", "blazer", 0.8),
            ("pear_shape", "a_line_skirt", 0.9),
            ("pear_shape", "straight_pants", 0.8)
        ]
        
        for body_shape, clothing_type, score in pear_recommendations:
            query = """
            MATCH (bs:BodyShape {type: $body_shape})
            MATCH (ct:ClothingType {name: $clothing_type})
            CREATE (bs)-[r:RECOMMENDS {score: $score}]->(ct)
            """
            self.execute_query(query, {
                "body_shape": body_shape,
                "clothing_type": clothing_type,
                "score": score
            })
        
        print("体型关系创建完成")
    
    def create_color_relationships(self):
        """创建颜色搭配关系"""
        color_combinations = [
            # 基础色搭配
            ("white", "black", 0.9),
            ("white", "navy_blue", 0.9),
            ("white", "gray", 0.8),
            ("black", "white", 0.9),
            ("black", "gray", 0.8),
            ("navy_blue", "white", 0.9),
            ("navy_blue", "beige", 0.8),
            ("gray", "white", 0.8),
            ("gray", "black", 0.8),
            
            # 互补色搭配
            ("red", "green", 0.7),
            ("blue", "orange", 0.7),
            ("yellow", "purple", 0.7),
            
            # 邻近色搭配
            ("blue", "green", 0.8),
            ("red", "orange", 0.8),
            ("yellow", "green", 0.8)
        ]
        
        for color1, color2, score in color_combinations:
            query = """
            MATCH (c1:Color {name: $color1})
            MATCH (c2:Color {name: $color2})
            CREATE (c1)-[r:COMBINES_WITH {score: $score}]->(c2)
            CREATE (c2)-[r2:COMBINES_WITH {score: $score}]->(c1)
            """
            self.execute_query(query, {
                "color1": color1,
                "color2": color2,
                "score": score
            })
        
        print("颜色关系创建完成")
    
    def create_fabric_relationships(self):
        """创建面料关系"""
        # 面料与季节关系
        fabric_season_relations = [
            ("cotton", "spring", 0.9),
            ("cotton", "summer", 0.9),
            ("linen", "spring", 0.8),
            ("linen", "summer", 0.9),
            ("silk", "spring", 0.8),
            ("silk", "summer", 0.9),
            ("wool", "autumn", 0.9),
            ("wool", "winter", 0.9),
            ("cashmere", "autumn", 0.8),
            ("cashmere", "winter", 0.9),
            ("denim", "spring", 0.7),
            ("denim", "autumn", 0.8)
        ]
        
        for fabric, season, score in fabric_season_relations:
            query = """
            MATCH (f:Fabric {name: $fabric})
            MATCH (s:Season {name: $season})
            CREATE (f)-[r:SUITABLE_FOR {score: $score}]->(s)
            """
            self.execute_query(query, {
                "fabric": fabric,
                "season": season,
                "score": score
            })
        
        print("面料关系创建完成")
    
    def create_style_relationships(self):
        """创建风格关系"""
        # 风格与颜色关系
        style_color_relations = [
            ("classic", "white", 0.9),
            ("classic", "black", 0.9),
            ("classic", "navy_blue", 0.9),
            ("minimalist", "white", 0.9),
            ("minimalist", "black", 0.9),
            ("minimalist", "gray", 0.8),
            ("bohemian", "brown", 0.8),
            ("bohemian", "orange", 0.7),
            ("streetwear", "black", 0.8),
            ("streetwear", "white", 0.7)
        ]
        
        for style, color, score in style_color_relations:
            query = """
            MATCH (s:Style {name: $style})
            MATCH (c:Color {name: $color})
            CREATE (s)-[r:USES_COLOR {score: $score}]->(c)
            """
            self.execute_query(query, {
                "style": style,
                "color": color,
                "score": score
            })
        
        print("风格关系创建完成")
    
    def create_occasion_relationships(self):
        """创建场合关系"""
        # 场合与服装类型关系
        occasion_clothing_relations = [
            ("business_formal", "suit", 0.9),
            ("business_formal", "dress_shirt", 0.9),
            ("business_casual", "blazer", 0.8),
            ("business_casual", "trousers", 0.8),
            ("casual", "t_shirt", 0.8),
            ("casual", "jeans", 0.8),
            ("party", "dress", 0.8),
            ("party", "heels", 0.7)
        ]
        
        for occasion, clothing_type, score in occasion_clothing_relations:
            query = """
            MATCH (o:Occasion {name: $occasion})
            MATCH (ct:ClothingType {name: $clothing_type})
            CREATE (o)-[r:REQUIRES {score: $score}]->(ct)
            """
            self.execute_query(query, {
                "occasion": occasion,
                "clothing_type": clothing_type,
                "score": score
            })
        
        print("场合关系创建完成")
    
    def create_weather_relationships(self):
        """创建天气关系"""
        # 天气与面料关系
        weather_fabric_relations = [
            ("sunny", "cotton", 0.9),
            ("sunny", "linen", 0.9),
            ("rainy", "waterproof", 0.9),
            ("snowy", "wool", 0.9),
            ("snowy", "cashmere", 0.8),
            ("cloudy", "cotton", 0.7),
            ("cloudy", "wool", 0.7)
        ]
        
        for weather, fabric, score in weather_fabric_relations:
            query = """
            MATCH (w:Weather {condition: $weather})
            MATCH (f:Fabric {name: $fabric})
            CREATE (w)-[r:RECOMMENDS_FABRIC {score: $score}]->(f)
            """
            self.execute_query(query, {
                "weather": weather,
                "fabric": fabric,
                "score": score
            })
        
        print("天气关系创建完成")
    
    def create_season_relationships(self):
        """创建季节关系"""
        # 季节与服装类型关系
        season_clothing_relations = [
            ("spring", "blazer", 0.8),
            ("spring", "trousers", 0.8),
            ("summer", "t_shirt", 0.9),
            ("summer", "shorts", 0.9),
            ("autumn", "sweater", 0.9),
            ("autumn", "jacket", 0.8),
            ("winter", "coat", 0.9),
            ("winter", "boots", 0.8)
        ]
        
        for season, clothing_type, score in season_clothing_relations:
            query = """
            MATCH (s:Season {name: $season})
            MATCH (ct:ClothingType {name: $clothing_type})
            CREATE (s)-[r:SUITABLE_FOR {score: $score}]->(ct)
            """
            self.execute_query(query, {
                "season": season,
                "clothing_type": clothing_type,
                "score": score
            })
        
        print("季节关系创建完成")
    
    def create_accessory_relationships(self):
        """创建配饰关系"""
        # 配饰与场合关系
        accessory_occasion_relations = [
            ("belt", "business_formal", 0.8),
            ("belt", "business_casual", 0.7),
            ("scarf", "business_casual", 0.7),
            ("scarf", "casual", 0.6),
            ("handbag", "all", 0.9),
            ("watch", "business_formal", 0.9),
            ("watch", "business_casual", 0.8),
            ("necklace", "party", 0.8),
            ("necklace", "date", 0.7),
            ("earrings", "party", 0.8),
            ("earrings", "date", 0.7)
        ]
        
        for accessory, occasion, score in accessory_occasion_relations:
            query = """
            MATCH (a:Accessory {name: $accessory})
            MATCH (o:Occasion {name: $occasion})
            CREATE (a)-[r:SUITABLE_FOR {score: $score}]->(o)
            """
            self.execute_query(query, {
                "accessory": accessory,
                "occasion": occasion,
                "score": score
            })
        
        print("配饰关系创建完成")
    
    def create_guideline_relationships(self):
        """创建指导原则关系"""
        # 指导原则与场合关系
        guideline_occasion_relations = [
            ("fit_first", "business_formal", 0.9),
            ("fit_first", "business_casual", 0.8),
            ("color_harmony", "all", 0.8),
            ("fabric_quality", "business_formal", 0.9),
            ("fabric_quality", "business_casual", 0.8),
            ("visual_balance", "all", 0.8),
            ("occasion_appropriate", "all", 0.9)
        ]
        
        for guideline, occasion, score in guideline_occasion_relations:
            query = """
            MATCH (g:Guideline {principle: $guideline})
            MATCH (o:Occasion {name: $occasion})
            CREATE (g)-[r:APPLIES_TO {score: $score}]->(o)
            """
            self.execute_query(query, {
                "guideline": guideline,
                "occasion": occasion,
                "score": score
            })
        
        print("指导原则关系创建完成")
    
    def create_outfit_formula_relationships(self):
        """创建搭配公式关系"""
        # 搭配公式与风格关系
        formula_style_relations = [
            ("business_formal_formula", "classic", 0.9),
            ("business_casual_formula", "business_casual", 0.9),
            ("smart_casual_formula", "minimalist", 0.8),
            ("casual_formula", "casual", 0.8)
        ]
        
        for formula, style, score in formula_style_relations:
            query = """
            MATCH (of:OutfitFormula {name: $formula})
            MATCH (s:Style {name: $style})
            CREATE (of)-[r:USES_STYLE {score: $score}]->(s)
            """
            self.execute_query(query, {
                "formula": formula,
                "style": style,
                "score": score
            })
        
        print("搭配公式关系创建完成")

def main():
    """主函数"""
    # Neo4j连接配置
    URI = "bolt://localhost:7687"
    USERNAME = "neo4j"
    PASSWORD = "12345678"
    
    # 创建知识图谱构建器
    builder = FashionKnowledgeGraphBuilder(URI, USERNAME, PASSWORD)
    
    try:
        # 构建知识图谱
        builder.build_knowledge_graph()
        
        # 验证数据
        print("\n验证数据...")
        result = builder.execute_query("MATCH (n) RETURN labels(n) as labels, count(n) as count")
        for record in result:
            print(f"{record['labels']}: {record['count']} 个节点")
        
    except Exception as e:
        print(f"构建知识图谱时出错: {e}")
    finally:
        builder.close()

if __name__ == "__main__":
    main()

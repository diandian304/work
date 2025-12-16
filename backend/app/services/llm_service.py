"""
大语言模型服务
支持硅基流动API
"""
import httpx
import json
from typing import Dict, List, Any, Optional
from ..config import settings

class LLMService:
    """LLM服务类"""
    
    def __init__(self):
        """初始化LLM客户端"""
        # 优先使用硅基流动API，如果没有配置则使用OpenAI API
        self.api_key = getattr(settings, 'SILICONFLOW_API_KEY', None) or getattr(settings, 'OPENAI_API_KEY', None)
        # 如果配置了硅基流动API密钥，使用硅基流动的Base URL，否则使用OpenAI的Base URL
        if getattr(settings, 'SILICONFLOW_API_KEY', None):
            self.api_base = getattr(settings, 'SILICONFLOW_API_BASE', 'https://api.siliconflow.cn/v1')
            self.model = getattr(settings, 'SILICONFLOW_MODEL', 'deepseek-chat')
        else:
            self.api_base = "https://api.openai.com/v1"
            self.model = "gpt-3.5-turbo"
        
        # 验证API密钥是否配置
        if not self.api_key:
            import logging
            logger = logging.getLogger(__name__)
            logger.warning("LLM API密钥未配置，LLM功能将不可用。请配置SILICONFLOW_API_KEY或OPENAI_API_KEY")
    
    async def _call_api(self, messages: List[Dict], max_tokens: int = 200, temperature: float = 0.7) -> str:
        """
        调用LLM API
        
        Args:
            messages: 消息列表
            max_tokens: 最大token数
            temperature: 温度参数
            
        Returns:
            str: API响应内容
        """
        # 检查API密钥是否配置
        if not self.api_key:
            raise Exception("LLM API密钥未配置，请检查SILICONFLOW_API_KEY或OPENAI_API_KEY环境变量")
        
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            # 硅基流动API使用标准OpenAI格式，需要model参数
            data = {
                "model": self.model,
                "messages": messages,
                "max_tokens": max_tokens,
                "temperature": temperature,
                "stream": False
            }
            
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{self.api_base}/chat/completions",
                    headers=headers,
                    json=data
                )
                
                # 更详细的错误处理
                if response.status_code == 401:
                    raise Exception(f"API认证失败（401），请检查API密钥是否正确: {self.api_base}")
                elif response.status_code == 429:
                    raise Exception(f"API请求过多（429），请稍后重试")
                elif response.status_code >= 500:
                    raise Exception(f"API服务器错误（{response.status_code}）")
                
                response.raise_for_status()
                result = response.json()
                
                # 检查响应格式
                if "choices" not in result or len(result.get("choices", [])) == 0:
                    raise Exception(f"API响应格式错误：缺少choices字段。响应: {result}")
                
                return result["choices"][0]["message"]["content"].strip()
                
        except httpx.TimeoutException:
            raise Exception(f"LLM API请求超时（30秒），请检查网络连接: {self.api_base}")
        except httpx.ConnectError:
            raise Exception(f"无法连接到LLM API服务器: {self.api_base}，请检查网络连接")
        except httpx.HTTPStatusError as e:
            error_text = e.response.text[:200] if e.response.text else "无详细信息"
            raise Exception(f"API调用失败: {e.response.status_code} - {error_text}")
        except Exception as e:
            raise Exception(f"LLM服务调用失败: {str(e)}")
    
    async def generate_recommendation_reason(self, clothing_item: Dict, weather: str, 
                                           temperature: float, style: str = None, 
                                           occasion: str = None) -> str:
        """
        生成推荐理由
        
        Args:
            clothing_item: 服装信息
            weather: 天气条件
            temperature: 温度
            style: 风格偏好
            occasion: 场合
            
        Returns:
            str: 推荐理由
        """
        try:
            prompt = f"""
            基于以下信息生成服装推荐理由：
            
            服装信息：{clothing_item}
            天气：{weather}
            温度：{temperature}°C
            风格偏好：{style or '无特定偏好'}
            场合：{occasion or '日常'}
            
            请生成一个简洁、有说服力的推荐理由（50字以内）：
            """
            
            messages = [
                {"role": "system", "content": "你是一个专业的时尚顾问，擅长根据天气、场合和个人偏好推荐服装。"},
                {"role": "user", "content": prompt}
            ]
            
            return await self._call_api(messages, max_tokens=100, temperature=0.7)
            
        except Exception as e:
            return f"推荐理由生成失败: {str(e)}"
    
    async def generate_inspiration_advice(self, analysis_result: Dict, 
                                        compatible_items: List[Dict]) -> str:
        """
        生成穿搭灵感建议
        
        Args:
            analysis_result: 图片分析结果
            compatible_items: 兼容的服装列表
            
        Returns:
            str: 穿搭建议
        """
        try:
            # 安全地提取置信度
            confidence_value = 0.0
            confidence = analysis_result.get('confidence', {})
            if isinstance(confidence, dict):
                confidence_value = confidence.get('category', confidence.get('color', 0.8))
            elif isinstance(confidence, (int, float)):
                confidence_value = float(confidence)
            
            # 格式化兼容服装列表为文字描述
            compatible_items_text = []
            for item in compatible_items[:3]:
                item_name = item.get('name', '')
                item_color = item.get('color', '')
                item_category = item.get('category', '')
                
                # 构建文字描述，如"蓝色牛仔裤"
                item_desc = ""
                if item_color:
                    # 将英文颜色转换为中文
                    color_map = {
                        'black': '黑色', 'white': '白色', 'brown': '棕色',
                        'red': '红色', 'orange': '橙色', 'yellow': '黄色',
                        'green': '绿色', 'blue': '蓝色', 'purple': '紫色',
                        'pink': '粉红色', 'gray': '灰色', 'grey': '灰色', 'beige': '米色'
                    }
                    color_cn = color_map.get(item_color.lower(), item_color)
                    item_desc += color_cn
                
                if item_category:
                    category_map = {
                        'top': '上衣', 'bottom': '裤子', 'dress': '裙子',
                        'outerwear': '外套', 'shoes': '鞋子', 'accessories': '配饰'
                    }
                    category_cn = category_map.get(item_category.lower(), item_category)
                    if item_desc:
                        item_desc += category_cn
                    else:
                        item_desc = category_cn
                
                if item_name and not item_desc:
                    item_desc = item_name
                elif item_name and item_desc:
                    item_desc = f"{item_desc}{item_name}"
                
                if item_desc:
                    compatible_items_text.append(item_desc)
            
            compatible_items_str = '、'.join(compatible_items_text) if compatible_items_text else '暂无'
            
            prompt = f"""
            基于图片分析结果生成穿搭建议：
            
            分析结果：
            - 服装类型：{analysis_result.get('category', '未知')}
            - 主要颜色：{analysis_result.get('color', '未知')}
            - 风格：{analysis_result.get('style', '未知')}
            - 置信度：{confidence_value:.2f}
            
            推荐搭配：{compatible_items_str}
            
            请生成具体的穿搭建议和搭配技巧（100字以内），建议中应包含推荐的服装描述，如"蓝色牛仔裤"、"白色T恤"等：
            """
            
            messages = [
                {"role": "system", "content": "你是一个专业的时尚搭配师，擅长根据服装特点提供搭配建议。"},
                {"role": "user", "content": prompt}
            ]
            
            return await self._call_api(messages, max_tokens=200, temperature=0.7)
            
        except Exception as e:
            return f"穿搭建议生成失败: {str(e)}"
    
    async def generate_style_analysis(self, clothing_items: List[Dict]) -> str:
        """
        生成风格分析
        
        Args:
            clothing_items: 服装列表
            
        Returns:
            str: 风格分析
        """
        try:
            prompt = f"""
            分析以下服装列表的整体风格：
            
            服装列表：{clothing_items}
            
            请分析：
            1. 整体风格特点
            2. 颜色搭配是否协调
            3. 适合的场合
            4. 改进建议
            
            请用简洁的语言回答：
            """
            
            messages = [
                {"role": "system", "content": "你是一个专业的时尚分析师，擅长分析服装搭配的整体效果。"},
                {"role": "user", "content": prompt}
            ]
            
            return await self._call_api(messages, max_tokens=300, temperature=0.7)
            
        except Exception as e:
            return f"风格分析生成失败: {str(e)}"
    
    async def generate_weather_advice(self, weather: str, temperature: float, 
                                    clothing_suggestions: List[Dict]) -> str:
        """
        生成天气穿搭建议
        
        Args:
            weather: 天气条件
            temperature: 温度
            clothing_suggestions: 服装建议
            
        Returns:
            str: 天气穿搭建议
        """
        try:
            prompt = f"""
            基于天气条件生成穿搭建议：
            
            天气：{weather}
            温度：{temperature}°C
            推荐服装：{clothing_suggestions}
            
            请提供：
            1. 为什么这些服装适合当前天气
            2. 需要注意的穿搭细节
            3. 其他建议
            
            请用简洁的语言回答：
            """
            
            messages = [
                {"role": "system", "content": "你是一个专业的天气穿搭顾问，擅长根据天气条件推荐合适的服装。"},
                {"role": "user", "content": prompt}
            ]
            
            return await self._call_api(messages, max_tokens=200, temperature=0.7)
            
        except Exception as e:
            return f"天气穿搭建议生成失败: {str(e)}"
    


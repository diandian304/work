"""
天气服务
"""
import httpx
from typing import Dict, Optional
from ..config import settings

class WeatherService:
    """天气服务类"""
    
    def __init__(self):
        """初始化天气服务"""
        self.amap_api_key = settings.AMAP_API_KEY
        self.weather_api_key = settings.WEATHER_API_KEY
    
    async def get_weather_by_location(self, latitude: float, longitude: float) -> Dict:
        """
        根据经纬度获取天气信息
        
        Args:
            latitude: 纬度
            longitude: 经度
            
        Returns:
            Dict: 天气信息
        """
        try:
            # 使用高德地图API获取天气信息
            url = "https://restapi.amap.com/v3/weather/weatherInfo"
            params = {
                "key": self.amap_api_key,
                "location": f"{longitude},{latitude}",
                "extensions": "all"
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.get(url, params=params)
                response.raise_for_status()
                data = response.json()
                
                if data["status"] == "1" and data["forecasts"]:
                    weather_info = data["forecasts"][0]["casts"][0]  # 获取今天天气
                    
                    return {
                        "weather": weather_info["dayweather"],
                        "temperature": int(weather_info["daytemp"]),
                        "temperature_min": int(weather_info["nighttemp"]),
                        "temperature_max": int(weather_info["daytemp"]),
                        "humidity": weather_info.get("humidity", "未知"),
                        "wind_direction": weather_info.get("daywind", "未知"),
                        "wind_power": weather_info.get("daypower", "未知"),
                        "date": weather_info["date"]
                    }
                else:
                    raise Exception("Failed to get weather data")
                    
        except Exception as e:
            raise Exception(f"Failed to get weather by location: {str(e)}")
    
    async def get_weather_by_city(self, city: str) -> Dict:
        """
        根据城市名获取天气信息
        
        Args:
            city: 城市名
            
        Returns:
            Dict: 天气信息
        """
        try:
            # 使用高德地图API获取天气信息
            url = "https://restapi.amap.com/v3/weather/weatherInfo"
            params = {
                "key": self.amap_api_key,
                "city": city,
                "extensions": "all"
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.get(url, params=params)
                response.raise_for_status()
                data = response.json()
                
                if data["status"] == "1" and data["forecasts"]:
                    weather_info = data["forecasts"][0]["casts"][0]  # 获取今天天气
                    
                    return {
                        "weather": weather_info["dayweather"],
                        "temperature": int(weather_info["daytemp"]),
                        "temperature_min": int(weather_info["nighttemp"]),
                        "temperature_max": int(weather_info["daytemp"]),
                        "humidity": weather_info.get("humidity", "未知"),
                        "wind_direction": weather_info.get("daywind", "未知"),
                        "wind_power": weather_info.get("daypower", "未知"),
                        "date": weather_info["date"],
                        "city": city
                    }
                else:
                    raise Exception("Failed to get weather data")
                    
        except Exception as e:
            raise Exception(f"Failed to get weather by city: {str(e)}")
    
    async def get_location_by_ip(self, ip: str = None) -> Dict:
        """
        根据IP获取位置信息
        
        Args:
            ip: IP地址，默认为None（使用当前IP）
            
        Returns:
            Dict: 位置信息
        """
        try:
            # 使用高德地图API获取位置信息
            url = "https://restapi.amap.com/v3/ip"
            params = {
                "key": self.amap_api_key,
                "ip": ip or ""
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.get(url, params=params)
                response.raise_for_status()
                data = response.json()
                
                if data["status"] == "1":
                    return {
                        "province": data["province"],
                        "city": data["city"],
                        "district": data["district"],
                        "latitude": float(data["rectangle"].split(";")[0].split(",")[1]),
                        "longitude": float(data["rectangle"].split(";")[0].split(",")[0])
                    }
                else:
                    raise Exception("Failed to get location data")
                    
        except Exception as e:
            raise Exception(f"Failed to get location by IP: {str(e)}")
    
    def get_weather_recommendation(self, weather: str, temperature: float) -> Dict:
        """
        根据天气条件获取穿搭建议
        
        Args:
            weather: 天气条件
            temperature: 温度
            
        Returns:
            Dict: 穿搭建议
        """
        try:
            # 根据天气和温度生成穿搭建议
            if temperature < 0:
                return {
                    "suggestion": "极寒天气，建议穿厚羽绒服、保暖内衣、厚裤子、雪地靴",
                    "colors": ["深色", "暖色"],
                    "materials": ["羽绒", "羊毛", "抓绒"],
                    "layers": "多层穿搭，注意保暖"
                }
            elif temperature < 10:
                return {
                    "suggestion": "寒冷天气，建议穿厚外套、毛衣、长裤、保暖鞋",
                    "colors": ["深色", "暖色"],
                    "materials": ["羊毛", "棉质", "抓绒"],
                    "layers": "适当增加层次"
                }
            elif temperature < 20:
                return {
                    "suggestion": "凉爽天气，建议穿薄外套、长袖、长裤、运动鞋",
                    "colors": ["中性色", "暖色"],
                    "materials": ["棉质", "牛仔", "针织"],
                    "layers": "单层或薄外套"
                }
            elif temperature < 30:
                return {
                    "suggestion": "温暖天气，建议穿短袖、薄长裤或短裤、运动鞋",
                    "colors": ["浅色", "亮色"],
                    "materials": ["棉质", "亚麻", "丝绸"],
                    "layers": "单层穿搭"
                }
            else:
                return {
                    "suggestion": "炎热天气，建议穿短袖、短裤、凉鞋，注意防晒",
                    "colors": ["浅色", "亮色"],
                    "materials": ["棉质", "亚麻", "透气面料"],
                    "layers": "轻薄单层"
                }
                
        except Exception as e:
            return {
                "suggestion": "无法获取穿搭建议",
                "colors": [],
                "materials": [],
                "layers": ""
            }
    
    def get_season_from_temperature(self, temperature: float) -> str:
        """
        根据温度判断季节
        
        Args:
            temperature: 温度
            
        Returns:
            str: 季节
        """
        if temperature < 5:
            return "winter"
        elif temperature < 15:
            return "autumn"
        elif temperature < 25:
            return "spring"
        else:
            return "summer"

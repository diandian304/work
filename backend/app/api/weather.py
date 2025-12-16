"""
天气和位置相关API
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional
from pydantic import BaseModel

from ..database import get_db
from ..models.user import User
from ..services.weather_service import WeatherService
from .auth import get_current_user

router = APIRouter()

class WeatherResponse(BaseModel):
    """天气信息响应"""
    weather: str
    temperature: int
    temperature_min: Optional[int] = None
    temperature_max: Optional[int] = None
    humidity: Optional[str] = None
    wind_direction: Optional[str] = None
    wind_power: Optional[str] = None
    date: Optional[str] = None
    city: Optional[str] = None

class LocationResponse(BaseModel):
    """位置信息响应"""
    province: str
    city: str
    district: Optional[str] = None
    latitude: float
    longitude: float

@router.get("/location", response_model=WeatherResponse)
async def get_weather_by_location(
    latitude: float = Query(..., description="纬度"),
    longitude: float = Query(..., description="经度"),
    current_user: User = Depends(get_current_user)
):
    #根据经纬度获取天气信息
    try:
        weather_service = WeatherService()
        weather_info = await weather_service.get_weather_by_location(latitude, longitude)
        return WeatherResponse(**weather_info)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"获取天气信息失败: {str(e)}"
        )

@router.get("/city", response_model=WeatherResponse)
async def get_weather_by_city(
    city: str = Query(..., description="城市名称"),
    current_user: User = Depends(get_current_user)
):
    #根据城市名获取天气信息
    try:
        weather_service = WeatherService()
        weather_info = await weather_service.get_weather_by_city(city)
        return WeatherResponse(**weather_info)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"获取天气信息失败: {str(e)}"
        )

@router.get("/ip", response_model=LocationResponse)
async def get_location_by_ip(
    ip: Optional[str] = Query(None, description="IP地址，不传则使用当前IP"),
    current_user: User = Depends(get_current_user)
):
    #根据IP获取位置信息
    try:
        weather_service = WeatherService()
        location_info = await weather_service.get_location_by_ip(ip)
        return LocationResponse(**location_info)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"获取位置信息失败: {str(e)}"
        )


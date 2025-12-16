import api from './index'

export const weatherApi = {
  // 根据经纬度获取天气
  getWeatherByLocation: (latitude, longitude) => 
    api.get('/weather/location', { params: { latitude, longitude } }),
  
  // 根据城市获取天气
  getWeatherByCity: (city) => 
    api.get('/weather/city', { params: { city } }),
  
  // 根据IP获取位置
  getLocationByIp: (ip = null) => {
    const params = ip ? { ip } : {}
    return api.get('/weather/ip', { params })
  }
}

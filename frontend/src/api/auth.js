import api from './index'

export const authApi = {
  // 用户注册
  register: (userData) => api.post('/auth/register', userData),
  
  // 用户登录
  login: (credentials) => api.post('/auth/login', credentials),
  
  // 获取当前用户信息
  getCurrentUser: () => api.get('/auth/me'),
  
  // 获取用户详细信息
  getUserProfile: () => api.get('/user/profile'),
  
  // 更新用户信息
  updateUserProfile: (userData) => api.put('/user/profile', userData),
  
  // 获取用户偏好
  getUserPreferences: () => api.get('/user/preferences'),
  
  // 创建用户偏好
  createUserPreferences: (preferences) => api.post('/user/preferences', preferences),
  
  // 更新用户偏好
  updateUserPreferences: (preferences) => api.put('/user/preferences', preferences)
}

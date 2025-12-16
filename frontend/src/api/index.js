/**
 * API请求配置模块
 * 配置axios实例，处理请求和响应拦截器
 */
import axios from 'axios'
import { ElMessage } from 'element-plus'
import { useUserStore } from '@/store/user'

// ==================== Axios实例配置 ====================
// 创建axios实例，配置基础URL和超时时间
const api = axios.create({
  baseURL: '/api',  // 后端API基础URL
  timeout: 60000,   // 请求超时时间
  headers: {
    'Content-Type': 'application/json'  // 默认请求头
  }
})

// 创建专门用于文件上传的axios实例，超时时间更长
export const uploadApi = axios.create({
  baseURL: '/api',
  timeout: 120000,  // 文件上传超时时间
  headers: {
    'Content-Type': 'application/json'
  }
})

// ==================== 文件上传请求拦截器 ====================
uploadApi.interceptors.request.use(
  (config) => {
    const userStore = useUserStore()
    if (userStore.token) {
      config.headers.Authorization = `Bearer ${userStore.token}`
    }

    if (config.data instanceof FormData) {
      delete config.headers['Content-Type']
    }
    
    return config
  },
  (error) => {
    console.error('上传请求配置错误:', error)
    return Promise.reject(error)
  }
)

// ==================== 文件上传响应拦截器 ====================
uploadApi.interceptors.response.use(
  (response) => {
    return response
  },
  (error) => {
    if (error.response) {
      const { status, data } = error.response
      
      switch (status) {
        case 401:
          ElMessage.error('登录已过期，请重新登录')
          const userStore = useUserStore()
          userStore.logout()
          break
        case 413:
          ElMessage.error('文件太大，请选择较小的图片')
          break
        case 500:
          ElMessage.error('上传失败，请稍后重试')
          break
        default:
          ElMessage.error(data?.detail || '上传失败')
      }
    } else if (error.request) {
      ElMessage.error('网络连接失败，请检查网络')
    } else {
      ElMessage.error('上传配置错误')
    }
    
    return Promise.reject(error)
  }
)

// ==================== 请求拦截器 ====================
// 在发送请求前自动添加认证token
api.interceptors.request.use(
  (config) => {
    // 从Pinia store获取JWT token
    const userStore = useUserStore()
    if (userStore.token) {
      // 添加Authorization头
      config.headers.Authorization = `Bearer ${userStore.token}`
    }

    if (config.data instanceof FormData) {
      delete config.headers['Content-Type']
    }
    
    return config
  },
  (error) => {
    // 请求配置错误处理
    console.error('请求配置错误:', error)
    return Promise.reject(error)
  }
)

// ==================== 响应拦截器 ====================
// 处理API响应，统一错误处理和用户提示
api.interceptors.response.use(
  (response) => {
    // 成功响应直接返回
    return response
  },
  (error) => {
    // 处理HTTP错误状态码
    if (error.response) {
      const { status, data } = error.response
      
      switch (status) {
        case 401:
          // 未授权，显示提示并清除用户状态
          ElMessage.error('登录已过期，请重新登录')
          const userStore = useUserStore()
          userStore.logout()
          break
          
        case 403:
          // 禁止访问
          ElMessage.error('没有权限访问')
          break
          
        case 404:
          // 资源不存在
          ElMessage.error('请求的资源不存在')
          break
          
        case 422:
          // 请求参数错误
          ElMessage.error(data?.detail || '请求参数错误')
          break
          
        case 500:
          // 服务器内部错误
          ElMessage.error('服务器内部错误')
          break
          
        default:
          // 其他错误
          ElMessage.error(data?.detail || '请求失败')
      }
    } else if (error.request) {
      // 网络错误
      ElMessage.error('网络连接失败')
    } else {
      // 其他错误
      ElMessage.error('请求配置错误')
    }
    
    return Promise.reject(error)
  }
)

// 导出配置好的axios实例
export default api

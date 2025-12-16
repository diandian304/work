import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { authApi } from '@/api/auth'
import { ElMessage } from 'element-plus'

export const useUserStore = defineStore('user', () => {
  // 状态
  const user = ref(null)
  const token = ref(localStorage.getItem('token') || '')
  const preferences = ref(null)
  const loading = ref(false)

  // 计算属性
  const isLoggedIn = computed(() => !!token.value && !!user.value)
  const userInfo = computed(() => user.value)
  const userPreferences = computed(() => preferences.value)

  // 动作
  const login = async (credentials) => {
    try {
      loading.value = true
      const response = await authApi.login(credentials)
      
      if (response.data.access_token) {
        token.value = response.data.access_token
        localStorage.setItem('token', token.value)
        
        // 获取用户信息
        await fetchUserInfo()
        
        ElMessage.success('登录成功')
        return true
      }
    } catch (error) {
      ElMessage.error(error.response?.data?.detail || '登录失败')
      return false
    } finally {
      loading.value = false
    }
  }

  const register = async (userData) => {
    try {
      loading.value = true
      const response = await authApi.register(userData)
      
      if (response.data) {
        ElMessage.success('注册成功，请登录')
        return true
      }
    } catch (error) {
      ElMessage.error(error.response?.data?.detail || '注册失败')
      return false
    } finally {
      loading.value = false
    }
  }

  const logout = () => {
    user.value = null
    token.value = ''
    preferences.value = null
    localStorage.removeItem('token')
    ElMessage.success('已退出登录')
  }

  const fetchUserInfo = async () => {
    try {
      if (!token.value) return
      
      const response = await authApi.getCurrentUser()
      user.value = response.data
      
      // 获取用户偏好
      await fetchUserPreferences()
    } catch (error) {
      console.error('获取用户信息失败:', error)
      if (error.response?.status === 401) {
        logout()
      }
    }
  }

  const fetchUserPreferences = async () => {
    try {
      if (!token.value) return
      
      const response = await authApi.getUserPreferences()
      preferences.value = response.data
    } catch (error) {
      console.error('获取用户偏好失败:', error)
    }
  }

  const updateUserInfo = async (userData) => {
    try {
      loading.value = true
      const response = await authApi.updateUserProfile(userData)
      user.value = response.data
      ElMessage.success('个人信息更新成功')
      return true
    } catch (error) {
      ElMessage.error(error.response?.data?.detail || '更新失败')
      return false
    } finally {
      loading.value = false
    }
  }

  const updateUserPreferences = async (preferencesData) => {
    try {
      loading.value = true
      const response = await authApi.updateUserPreferences(preferencesData)
      preferences.value = response.data
      ElMessage.success('偏好设置更新成功')
      return true
    } catch (error) {
      ElMessage.error(error.response?.data?.detail || '更新失败')
      return false
    } finally {
      loading.value = false
    }
  }

  const initUser = async () => {
    if (token.value) {
      await fetchUserInfo()
    }
  }

  return {
    // 状态
    user,
    token,
    preferences,
    loading,
    
    // 计算属性
    isLoggedIn,
    userInfo,
    userPreferences,
    
    // 动作
    login,
    register,
    logout,
    fetchUserInfo,
    fetchUserPreferences,
    updateUserInfo,
    updateUserPreferences,
    initUser
  }
})

<template>
  <div class="login-page">
    <div class="login-container">
      <div class="login-form">
        <div class="form-header">
          <h2>登录</h2>
          <p>欢迎回来，请登录您的账户</p>
        </div>
        
        <el-form
          ref="loginFormRef"
          :model="loginForm"
          :rules="loginRules"
          @submit.prevent="handleLogin"
          class="form"
        >
          <el-form-item prop="username">
            <el-input
              v-model="loginForm.username"
              placeholder="用户名"
              size="large"
              :prefix-icon="User"
            />
          </el-form-item>
          
          <el-form-item prop="password">
            <el-input
              v-model="loginForm.password"
              type="password"
              placeholder="密码"
              size="large"
              :prefix-icon="Lock"
              show-password
            />
          </el-form-item>
          
          <el-form-item>
            <div class="form-options">
              <el-checkbox v-model="rememberMe">记住我</el-checkbox>
              <a href="#" class="forgot-password">忘记密码？</a>
            </div>
          </el-form-item>
          
          <el-form-item>
            <el-button
              type="primary"
              size="large"
              :loading="loading"
              @click="handleLogin"
              class="login-button"
            >
              登录
            </el-button>
          </el-form-item>
        </el-form>
        
        <div class="form-footer">
          <p>还没有账户？ <router-link to="/register" class="register-link">立即注册</router-link></p>
        </div>
      </div>
      
      <div class="login-image">
        <div class="image-content">
          <el-icon size="120" color="var(--primary-color)">
            <User />
          </el-icon>
          <h3>智能穿搭推荐</h3>
          <p>让AI成为您的专属时尚顾问</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { User, Lock } from '@element-plus/icons-vue'
import { useUserStore } from '@/store/user'
import { ElMessage } from 'element-plus'

const router = useRouter()
const userStore = useUserStore()

// 表单引用
const loginFormRef = ref()

// 表单数据
const loginForm = reactive({
  username: '',
  password: ''
})

// 表单验证规则
const loginRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 20, message: '用户名长度在 3 到 20 个字符', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, max: 20, message: '密码长度在 6 到 20 个字符', trigger: 'blur' }
  ]
}

// 其他状态
const rememberMe = ref(false)
const loading = ref(false)

// 处理登录
const handleLogin = async () => {
  if (!loginFormRef.value) return
  
  try {
    const valid = await loginFormRef.value.validate()
    if (!valid) return
    
    loading.value = true
    const success = await userStore.login(loginForm)
    
    if (success) {
      router.push('/dashboard')
    }
  } catch (error) {
    console.error('登录失败:', error)
  } finally {
    loading.value = false
  }
}
</script>

<style lang="scss" scoped>
.login-page {
  min-height: 100vh;
  background: var(--gradient-soft);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: var(--spacing-base);
}

.login-container {
  background: var(--bg-color-light);
  border-radius: var(--border-radius-xl);
  box-shadow: var(--shadow-heavy);
  display: grid;
  grid-template-columns: 1fr 1fr;
  max-width: 900px;
  width: 100%;
  overflow: hidden;
}

.login-form {
  padding: var(--spacing-3xl);
  display: flex;
  flex-direction: column;
  justify-content: center;
}

.form-header {
  text-align: center;
  margin-bottom: var(--spacing-xl);
  
  h2 {
    font-size: var(--font-size-3xl);
    font-weight: 600;
    color: var(--text-color-dark);
    margin-bottom: var(--spacing-sm);
  }
  
  p {
    color: var(--text-color-light);
    font-size: var(--font-size-base);
  }
}

.form {
  .el-form-item {
    margin-bottom: var(--spacing-lg);
  }
  
  .el-input {
    :deep(.el-input__wrapper) {
      border-radius: var(--border-radius-base);
      box-shadow: none;
      border: 2px solid var(--border-color);
      
      &:hover {
        border-color: var(--primary-color);
      }
      
      &.is-focus {
        border-color: var(--primary-color);
        box-shadow: 0 0 0 3px rgba(184, 230, 213, 0.1);
      }
    }
  }
}

.form-options {
  display: flex;
  justify-content: space-between;
  align-items: center;
  width: 100%;
  
  .forgot-password {
    color: var(--primary-color);
    text-decoration: none;
    font-size: var(--font-size-sm);
    
    &:hover {
      text-decoration: underline;
    }
  }
}

.login-button {
  width: 100%;
  height: 48px;
  font-size: var(--font-size-base);
  font-weight: 600;
  background: var(--gradient-primary);
  border: none;
  border-radius: var(--border-radius-base);
  
  &:hover {
    background: var(--primary-color-dark);
  }
}

.form-footer {
  text-align: center;
  margin-top: var(--spacing-xl);
  
  p {
    color: var(--text-color-light);
    font-size: var(--font-size-sm);
  }
  
  .register-link {
    color: var(--primary-color);
    text-decoration: none;
    font-weight: 600;
    
    &:hover {
      text-decoration: underline;
    }
  }
}

.login-image {
  background: var(--gradient-primary);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: var(--spacing-3xl);
  text-align: center;
}

.image-content {
  color: var(--text-color-white);
  
  h3 {
    font-size: var(--font-size-2xl);
    font-weight: 600;
    margin: var(--spacing-lg) 0 var(--spacing-base);
  }
  
  p {
    font-size: var(--font-size-base);
    opacity: 0.9;
  }
}

@media (max-width: 768px) {
  .login-container {
    grid-template-columns: 1fr;
    max-width: 400px;
  }
  
  .login-image {
    display: none;
  }
  
  .login-form {
    padding: var(--spacing-xl);
  }
}
</style>

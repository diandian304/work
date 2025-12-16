<template>
  <div class="register-page">
    <div class="register-container">
      <div class="register-form">
        <div class="form-header">
          <h2>注册</h2>
          <p>创建您的账户，开始智能穿搭之旅</p>
        </div>
        
        <el-form
          ref="registerFormRef"
          :model="registerForm"
          :rules="registerRules"
          @submit.prevent="handleRegister"
          class="form"
        >
          <el-form-item prop="username">
            <el-input
              v-model="registerForm.username"
              placeholder="用户名"
              size="large"
              :prefix-icon="User"
            />
          </el-form-item>
          
          <el-form-item prop="email">
            <el-input
              v-model="registerForm.email"
              type="email"
              placeholder="邮箱"
              size="large"
              :prefix-icon="Message"
            />
          </el-form-item>
          
          <el-form-item prop="password">
            <el-input
              v-model="registerForm.password"
              type="password"
              placeholder="密码"
              size="large"
              :prefix-icon="Lock"
              show-password
            />
          </el-form-item>
          
          <el-form-item prop="confirmPassword">
            <el-input
              v-model="registerForm.confirmPassword"
              type="password"
              placeholder="确认密码"
              size="large"
              :prefix-icon="Lock"
              show-password
            />
          </el-form-item>
          
          <!-- 身体信息 -->
          <div class="section-title">身体信息</div>
          
          <div class="form-row">
            <el-form-item prop="height" class="form-item-half">
              <el-input
                v-model.number="registerForm.height"
                placeholder="身高 (cm)"
                size="large"
                type="number"
              >
                <template #suffix>cm</template>
              </el-input>
            </el-form-item>
            
            <el-form-item prop="weight" class="form-item-half">
              <el-input
                v-model.number="registerForm.weight"
                placeholder="体重 (kg)"
                size="large"
                type="number"
              >
                <template #suffix>kg</template>
              </el-input>
            </el-form-item>
          </div>
          
          <div class="form-row">
            <el-form-item prop="bust" class="form-item-third">
              <el-input
                v-model.number="registerForm.bust"
                placeholder="胸围 (cm)"
                size="large"
                type="number"
              >
                <template #suffix>cm</template>
              </el-input>
            </el-form-item>
            
            <el-form-item prop="waist" class="form-item-third">
              <el-input
                v-model.number="registerForm.waist"
                placeholder="腰围 (cm)"
                size="large"
                type="number"
              >
                <template #suffix>cm</template>
              </el-input>
            </el-form-item>
            
            <el-form-item prop="hips" class="form-item-third">
              <el-input
                v-model.number="registerForm.hips"
                placeholder="臀围 (cm)"
                size="large"
                type="number"
              >
                <template #suffix>cm</template>
              </el-input>
            </el-form-item>
          </div>
          
          <el-form-item prop="bodyType">
            <el-select
              v-model="registerForm.bodyType"
              placeholder="选择体型"
              size="large"
              style="width: 100%"
            >
              <el-option label="梨形" value="pear" />
              <el-option label="苹果型" value="apple" />
              <el-option label="沙漏型" value="hourglass" />
              <el-option label="矩形" value="rectangle" />
              <el-option label="倒三角" value="inverted_triangle" />
            </el-select>
          </el-form-item>
          
          <el-form-item>
            <el-checkbox v-model="agreeTerms">
              我已阅读并同意 <a href="#" class="terms-link">服务条款</a> 和 <a href="#" class="terms-link">隐私政策</a>
            </el-checkbox>
          </el-form-item>
          
          <el-form-item>
            <el-button
              type="primary"
              size="large"
              :loading="loading"
              :disabled="!agreeTerms"
              @click="handleRegister"
              class="register-button"
            >
              注册
            </el-button>
          </el-form-item>
        </el-form>
        
        <div class="form-footer">
          <p>已有账户？ <router-link to="/login" class="login-link">立即登录</router-link></p>
        </div>
      </div>
      
      <div class="register-image">
        <div class="image-content">
          <el-icon size="120" color="var(--secondary-color)">
            <UserFilled />
          </el-icon>
          <h3>个性化推荐</h3>
          <p>完善您的身体信息，获得更精准的穿搭建议</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { User, Message, Lock, UserFilled } from '@element-plus/icons-vue'
import { useUserStore } from '@/store/user'
import { ElMessage } from 'element-plus'

const router = useRouter()
const userStore = useUserStore()

// 表单引用
const registerFormRef = ref()

// 表单数据
const registerForm = reactive({
  username: '',
  email: '',
  password: '',
  confirmPassword: '',
  height: null,
  weight: null,
  bust: null,
  waist: null,
  hips: null,
  bodyType: ''
})

// 表单验证规则
const registerRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 20, message: '用户名长度在 3 到 20 个字符', trigger: 'blur' }
  ],
  email: [
    { required: true, message: '请输入邮箱', trigger: 'blur' },
    { type: 'email', message: '请输入正确的邮箱格式', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, max: 20, message: '密码长度在 6 到 20 个字符', trigger: 'blur' }
  ],
  confirmPassword: [
    { required: true, message: '请确认密码', trigger: 'blur' },
    {
      validator: (rule, value, callback) => {
        if (value !== registerForm.password) {
          callback(new Error('两次输入密码不一致'))
        } else {
          callback()
        }
      },
      trigger: 'blur'
    }
  ],
  height: [
    { required: true, message: '请输入身高', trigger: 'blur' },
    { type: 'number', min: 100, max: 250, message: '身高应在100-250cm之间', trigger: 'blur' }
  ],
  weight: [
    { required: true, message: '请输入体重', trigger: 'blur' },
    { type: 'number', min: 30, max: 200, message: '体重应在30-200kg之间', trigger: 'blur' }
  ],
  bust: [
    { type: 'number', min: 50, max: 150, message: '胸围应在50-150cm之间', trigger: 'blur' }
  ],
  waist: [
    { type: 'number', min: 40, max: 150, message: '腰围应在40-150cm之间', trigger: 'blur' }
  ],
  hips: [
    { type: 'number', min: 50, max: 150, message: '臀围应在50-150cm之间', trigger: 'blur' }
  ],
  bodyType: [
    { required: true, message: '请选择体型', trigger: 'change' }
  ]
}

// 其他状态
const agreeTerms = ref(false)
const loading = ref(false)

// 处理注册
const handleRegister = async () => {
  if (!registerFormRef.value) return
  
  try {
    const valid = await registerFormRef.value.validate()
    if (!valid) return
    
    if (!agreeTerms.value) {
      ElMessage.warning('请先同意服务条款和隐私政策')
      return
    }
    
    loading.value = true
    
    // 准备注册数据
    const registerData = {
      username: registerForm.username,
      email: registerForm.email,
      password: registerForm.password,
      height: registerForm.height,
      weight: registerForm.weight,
      bust: registerForm.bust,
      waist: registerForm.waist,
      hips: registerForm.hips,
      body_type: registerForm.bodyType
    }
    
    const success = await userStore.register(registerData)
    
    if (success) {
      router.push('/login')
    }
  } catch (error) {
    console.error('注册失败:', error)
  } finally {
    loading.value = false
  }
}
</script>

<style lang="scss" scoped>
.register-page {
  min-height: 100vh;
  background: var(--gradient-soft);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: var(--spacing-base);
}

.register-container {
  background: var(--bg-color-light);
  border-radius: var(--border-radius-xl);
  box-shadow: var(--shadow-heavy);
  display: grid;
  grid-template-columns: 1fr 1fr;
  max-width: 1000px;
  width: 100%;
  overflow: hidden;
}

.register-form {
  padding: var(--spacing-3xl);
  display: flex;
  flex-direction: column;
  justify-content: center;
  max-height: 90vh;
  overflow-y: auto;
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

.section-title {
  font-size: var(--font-size-lg);
  font-weight: 600;
  color: var(--text-color-dark);
  margin: var(--spacing-lg) 0 var(--spacing-base);
  padding-bottom: var(--spacing-xs);
  border-bottom: 2px solid var(--primary-color);
}

.form {
  .el-form-item {
    margin-bottom: var(--spacing-base);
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
  
  .el-select {
    :deep(.el-select__wrapper) {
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

.form-row {
  display: grid;
  gap: var(--spacing-base);
  
  &.form-row-2 {
    grid-template-columns: 1fr 1fr;
  }
  
  &.form-row-3 {
    grid-template-columns: 1fr 1fr 1fr;
  }
}

.form-item-half {
  grid-column: span 1;
}

.form-item-third {
  grid-column: span 1;
}

.terms-link {
  color: var(--primary-color);
  text-decoration: none;
  
  &:hover {
    text-decoration: underline;
  }
}

.register-button {
  width: 100%;
  height: 48px;
  font-size: var(--font-size-base);
  font-weight: 600;
  background: var(--gradient-secondary);
  border: none;
  border-radius: var(--border-radius-base);
  
  &:hover {
    background: var(--secondary-color-dark);
  }
  
  &:disabled {
    background: var(--border-color);
    color: var(--text-color-light);
  }
}

.form-footer {
  text-align: center;
  margin-top: var(--spacing-xl);
  
  p {
    color: var(--text-color-light);
    font-size: var(--font-size-sm);
  }
  
  .login-link {
    color: var(--secondary-color);
    text-decoration: none;
    font-weight: 600;
    
    &:hover {
      text-decoration: underline;
    }
  }
}

.register-image {
  background: var(--gradient-secondary);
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
  .register-container {
    grid-template-columns: 1fr;
    max-width: 500px;
  }
  
  .register-image {
    display: none;
  }
  
  .register-form {
    padding: var(--spacing-xl);
  }
  
  .form-row {
    grid-template-columns: 1fr !important;
  }
}

@media (max-width: 480px) {
  .register-form {
    padding: var(--spacing-base);
  }
}
</style>

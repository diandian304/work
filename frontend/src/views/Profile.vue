<template>
  <div class="profile">
    <div class="page-header">
      <h1>
        <i class="fas fa-user-circle mr-2"></i>
        个人中心
      </h1>
      <p>管理您的个人信息和偏好设置</p>
    </div>
    
    <div class="page-content">
      <!-- 未登录状态：显示登录/注册 -->
      <div v-if="!userStore.isLoggedIn" class="auth-section">
        <el-tabs v-model="activeTab" class="auth-tabs">
          <el-tab-pane label="登录" name="login">
            <div class="auth-form-container">
              <el-form
                ref="loginFormRef"
                :model="loginForm"
                :rules="loginRules"
                @submit.prevent="handleLogin"
                class="auth-form"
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
                    :loading="loginLoading"
                    @click="handleLogin"
                    class="auth-button"
                  >
                    登录
                  </el-button>
                </el-form-item>
              </el-form>
            </div>
          </el-tab-pane>
          
          <el-tab-pane label="注册" name="register">
            <div class="auth-form-container">
              <el-form
                ref="registerFormRef"
                :model="registerForm"
                :rules="registerRules"
                @submit.prevent="handleRegister"
                class="auth-form"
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
                    :loading="registerLoading"
                    :disabled="!agreeTerms"
                    @click="handleRegister"
                    class="auth-button"
                  >
                    注册
                  </el-button>
                </el-form-item>
              </el-form>
            </div>
          </el-tab-pane>
        </el-tabs>
      </div>
      
      <!-- 已登录状态：显示用户信息 -->
      <div v-else class="user-info-section">
        <div class="info-cards">
          <!-- 用户基本信息卡片 -->
          <el-card class="info-card" shadow="hover">
            <template #header>
              <div class="card-header">
                <i class="fas fa-user"></i>
                <span>基本信息</span>
              </div>
            </template>
            <div class="user-info">
              <div class="info-item">
                <label>用户名：</label>
                <span>{{ userStore.userInfo?.username || '未设置' }}</span>
              </div>
              <div class="info-item">
                <label>邮箱：</label>
                <span>{{ userStore.userInfo?.email || '未设置' }}</span>
              </div>
              <div class="info-item">
                <label>身高：</label>
                <span>{{ userStore.userInfo?.height ? `${userStore.userInfo.height}cm` : '未设置' }}</span>
              </div>
              <div class="info-item">
                <label>体重：</label>
                <span>{{ userStore.userInfo?.weight ? `${userStore.userInfo.weight}kg` : '未设置' }}</span>
              </div>
              <div class="info-divider"></div>
              <div class="info-section-title">三维信息</div>
              <div class="info-item">
                <label>胸围：</label>
                <span>{{ userStore.userInfo?.bust ? `${userStore.userInfo.bust}cm` : '未设置' }}</span>
              </div>
              <div class="info-item">
                <label>腰围：</label>
                <span>{{ userStore.userInfo?.waist ? `${userStore.userInfo.waist}cm` : '未设置' }}</span>
              </div>
              <div class="info-item">
                <label>臀围：</label>
                <span>{{ userStore.userInfo?.hips ? `${userStore.userInfo.hips}cm` : '未设置' }}</span>
              </div>
              <div class="info-divider"></div>
              <div class="info-item">
                <label>体型：</label>
                <span>{{ getBodyTypeText(userStore.userInfo?.body_type) || '未设置' }}</span>
              </div>
            </div>
            <div class="card-actions">
              <el-button type="primary" @click="showEditDialog = true">
                <i class="fas fa-edit mr-1"></i>
                编辑信息
              </el-button>
              <el-button type="danger" @click="handleLogout">
                <i class="fas fa-sign-out-alt mr-1"></i>
                退出登录
              </el-button>
            </div>
          </el-card>
          
          <!-- 用户偏好设置卡片 -->
          <el-card class="info-card" shadow="hover">
            <template #header>
              <div class="card-header">
                <i class="fas fa-heart"></i>
                <span>偏好设置</span>
              </div>
            </template>
            <div class="user-info" v-if="userStore.userPreferences">
              <div class="info-item">
                <label>偏好风格：</label>
                <span>{{ userStore.userPreferences.preferred_styles || '未设置' }}</span>
              </div>
              <div class="info-item">
                <label>偏好颜色：</label>
                <span>{{ userStore.userPreferences.preferred_colors || '未设置' }}</span>
              </div>
              <div class="info-item">
                <label>偏好季节：</label>
                <span>{{ userStore.userPreferences.preferred_seasons || '未设置' }}</span>
              </div>
              <div class="info-item">
                <label>偏好场合：</label>
                <span>{{ userStore.userPreferences.preferred_occasions || '未设置' }}</span>
              </div>
            </div>
            <div v-else class="empty-preferences">
              <el-empty description="暂无偏好设置" :image-size="80" />
            </div>
            <div class="card-actions">
              <el-button type="primary" @click="showPreferencesDialog = true">
                <i class="fas fa-cog mr-1"></i>
                设置偏好
              </el-button>
            </div>
          </el-card>
          
          <!-- 位置和天气卡片 -->
          <el-card class="info-card weather-card" shadow="hover">
            <template #header>
              <div class="card-header">
                <i class="fas fa-cloud-sun"></i>
                <span>位置与天气</span>
              </div>
            </template>
            <div class="weather-content" v-loading="weatherLoading">
              <div v-if="!locationInfo && !weatherInfo" class="weather-empty">
                <p>请选择位置以查看天气信息</p>
                <el-button type="primary" @click="showLocationDialog = true">
                  <i class="fas fa-map-marker-alt mr-1"></i>
                  设置位置
                </el-button>
              </div>
              
              <div v-else class="weather-info">
                <div class="location-section">
                  <div class="location-display">
                    <i class="fas fa-map-marker-alt location-icon"></i>
                    <div class="location-text">
                      <div class="location-city">{{ locationInfo?.city || '未设置' }}</div>
                      <div class="location-detail" v-if="locationInfo">
                        {{ locationInfo.province }}{{ locationInfo.district ? ` · ${locationInfo.district}` : '' }}
                      </div>
                    </div>
                    <el-button 
                      type="primary" 
                      size="small" 
                      circle
                      @click="showLocationDialog = true"
                      :icon="Edit"
                    />
                  </div>
                </div>
                
                <div v-if="weatherInfo" class="weather-display">
                  <div class="weather-main">
                    <div class="weather-temp">{{ weatherInfo.temperature }}°</div>
                    <div class="weather-desc">
                      <div class="weather-type">{{ weatherInfo.weather }}</div>
                      <div class="weather-range" v-if="weatherInfo.temperature_min && weatherInfo.temperature_max">
                        {{ weatherInfo.temperature_min }}° / {{ weatherInfo.temperature_max }}°
                      </div>
                    </div>
                    <i :class="getWeatherIcon(weatherInfo.weather)" class="weather-icon"></i>
                  </div>
                  
                  <div class="weather-details" v-if="weatherInfo.humidity || weatherInfo.wind_direction">
                    <div class="detail-item" v-if="weatherInfo.humidity">
                      <i class="fas fa-tint"></i>
                      <span>湿度 {{ weatherInfo.humidity }}</span>
                    </div>
                    <div class="detail-item" v-if="weatherInfo.wind_direction">
                      <i class="fas fa-wind"></i>
                      <span>{{ weatherInfo.wind_direction }} {{ weatherInfo.wind_power || '' }}</span>
                    </div>
                  </div>
                </div>
                
                <div class="weather-actions">
                  <el-button type="primary" @click="refreshWeather" :loading="weatherLoading">
                    <i class="fas fa-sync-alt mr-1"></i>
                    刷新天气
                  </el-button>
                </div>
              </div>
            </div>
          </el-card>
        </div>
      </div>
      
      <!-- 位置设置对话框 -->
      <el-dialog
        v-model="showLocationDialog"
        title="设置位置"
        width="500px"
        :close-on-click-modal="false"
      >
        <el-form label-width="100px">
          <el-form-item label="城市名称">
            <el-input 
              v-model="manualCity" 
              placeholder="请输入城市名称，如：北京、上海"
              @keyup.enter="handleSetLocation"
            />
          </el-form-item>
        </el-form>
        
        <template #footer>
          <el-button @click="showLocationDialog = false">取消</el-button>
          <el-button 
            type="primary" 
            @click="handleSetLocation" 
            :loading="weatherLoading"
          >
            确认
          </el-button>
        </template>
      </el-dialog>
      
      <!-- 编辑用户信息对话框 -->
      <el-dialog
        v-model="showEditDialog"
        title="编辑个人信息"
        width="600px"
        :close-on-click-modal="false"
      >
        <el-form
          ref="editFormRef"
          :model="editForm"
          label-width="100px"
        >
          <el-form-item label="用户名">
            <el-input v-model="editForm.username" />
          </el-form-item>
          <el-form-item label="邮箱">
            <el-input v-model="editForm.email" type="email" />
          </el-form-item>
          <el-form-item label="身高 (cm)">
            <el-input v-model.number="editForm.height" type="number" />
          </el-form-item>
          <el-form-item label="体重 (kg)">
            <el-input v-model.number="editForm.weight" type="number" />
          </el-form-item>
          <el-divider content-position="left">
            <span style="font-size: 16px; font-weight: 600; color: #a8e6cf;">三维信息</span>
          </el-divider>
          <div class="form-row-3d">
            <el-form-item label="胸围 (cm)" class="form-item-3d">
              <el-input v-model.number="editForm.bust" type="number" />
            </el-form-item>
            <el-form-item label="腰围 (cm)" class="form-item-3d">
              <el-input v-model.number="editForm.waist" type="number" />
            </el-form-item>
            <el-form-item label="臀围 (cm)" class="form-item-3d">
              <el-input v-model.number="editForm.hips" type="number" />
            </el-form-item>
          </div>
          <el-form-item label="体型">
            <el-select v-model="editForm.bodyType" placeholder="选择体型" style="width: 100%">
              <el-option label="梨形" value="pear" />
              <el-option label="苹果型" value="apple" />
              <el-option label="沙漏型" value="hourglass" />
              <el-option label="矩形" value="rectangle" />
              <el-option label="倒三角" value="inverted_triangle" />
            </el-select>
          </el-form-item>
        </el-form>
        <template #footer>
          <el-button @click="showEditDialog = false">取消</el-button>
          <el-button type="primary" :loading="updating" @click="handleUpdateUserInfo">
            保存
          </el-button>
        </template>
      </el-dialog>
      
      <!-- 设置偏好对话框 -->
      <el-dialog
        v-model="showPreferencesDialog"
        title="设置偏好"
        width="600px"
        :close-on-click-modal="false"
      >
        <el-form
          ref="preferencesFormRef"
          :model="preferencesForm"
          label-width="120px"
        >
          <el-form-item label="偏好风格">
            <el-input v-model="preferencesForm.preferred_styles" placeholder="如：休闲、正式、运动等" />
          </el-form-item>
          <el-form-item label="偏好颜色">
            <el-input v-model="preferencesForm.preferred_colors" placeholder="如：黑色、白色、蓝色等" />
          </el-form-item>
          <el-form-item label="偏好季节">
            <el-input v-model="preferencesForm.preferred_seasons" placeholder="如：春季、夏季、秋季、冬季" />
          </el-form-item>
          <el-form-item label="偏好场合">
            <el-input v-model="preferencesForm.preferred_occasions" placeholder="如：工作、约会、运动等" />
          </el-form-item>
          <el-form-item label="预算范围">
            <el-input v-model="preferencesForm.budget_range" placeholder="如：100-500元" />
          </el-form-item>
          <el-form-item label="品牌偏好">
            <el-input v-model="preferencesForm.brand_preferences" placeholder="如：ZARA、H&M等" />
          </el-form-item>
        </el-form>
        <template #footer>
          <el-button @click="showPreferencesDialog = false">取消</el-button>
          <el-button type="primary" :loading="updatingPreferences" @click="handleUpdatePreferences">
            保存
          </el-button>
        </template>
      </el-dialog>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import { User, Lock, Message, Edit } from '@element-plus/icons-vue'
import { useUserStore } from '@/store/user'
import { ElMessage, ElMessageBox } from 'element-plus'
import { weatherApi } from '@/api/weather'

const router = useRouter()
const userStore = useUserStore()

// 选项卡
const activeTab = ref('login')

// 登录表单
const loginFormRef = ref()
const loginForm = reactive({
  username: '',
  password: ''
})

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

const rememberMe = ref(false)
const loginLoading = ref(false)

// 注册表单
const registerFormRef = ref()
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

const agreeTerms = ref(false)
const registerLoading = ref(false)

// 编辑表单
const editFormRef = ref()
const showEditDialog = ref(false)
const updating = ref(false)
const editForm = reactive({
  username: '',
  email: '',
  height: null,
  weight: null,
  bust: null,
  waist: null,
  hips: null,
  bodyType: ''
})

// 偏好设置表单
const preferencesFormRef = ref()
const showPreferencesDialog = ref(false)
const updatingPreferences = ref(false)
const preferencesForm = reactive({
  preferred_styles: '',
  preferred_colors: '',
  preferred_seasons: '',
  preferred_occasions: '',
  budget_range: '',
  brand_preferences: ''
})

// 方法
const handleLogin = async () => {
  if (!loginFormRef.value) return
  
  try {
    const valid = await loginFormRef.value.validate()
    if (!valid) return
    
    loginLoading.value = true
    const success = await userStore.login(loginForm)
    
    if (success) {
      ElMessage.success('登录成功')
      // 重置表单
      Object.assign(loginForm, {
        username: '',
        password: ''
      })
      // 跳转到首页或刷新当前页面
      window.location.reload()
    }
  } catch (error) {
    console.error('登录失败:', error)
  } finally {
    loginLoading.value = false
  }
}

const handleRegister = async () => {
  if (!registerFormRef.value) return
  
  try {
    const valid = await registerFormRef.value.validate()
    if (!valid) return
    
    if (!agreeTerms.value) {
      ElMessage.warning('请先同意服务条款和隐私政策')
      return
    }
    
    registerLoading.value = true
    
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
      // 切换到登录选项卡
      activeTab.value = 'login'
      // 预填充用户名
      loginForm.username = registerForm.username
      // 重置注册表单
      Object.assign(registerForm, {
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
      agreeTerms.value = false
    }
  } catch (error) {
    console.error('注册失败:', error)
  } finally {
    registerLoading.value = false
  }
}

const handleLogout = async () => {
  try {
    await ElMessageBox.confirm(
      '确定要退出登录吗？',
      '确认退出',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    userStore.logout()
    router.push('/')
  } catch (error) {
    if (error !== 'cancel') {
      console.error('退出失败:', error)
    }
  }
}

const handleUpdateUserInfo = async () => {
  updating.value = true
  try {
    const updateData = {
      username: editForm.username,
      email: editForm.email,
      height: editForm.height,
      weight: editForm.weight,
      bust: editForm.bust,
      waist: editForm.waist,
      hips: editForm.hips,
      body_type: editForm.bodyType
    }
    
    const success = await userStore.updateUserInfo(updateData)
    if (success) {
      showEditDialog.value = false
      await userStore.fetchUserInfo()
    }
  } catch (error) {
    console.error('更新失败:', error)
  } finally {
    updating.value = false
  }
}

const handleUpdatePreferences = async () => {
  updatingPreferences.value = true
  try {
    const success = await userStore.updateUserPreferences(preferencesForm)
    if (success) {
      showPreferencesDialog.value = false
      await userStore.fetchUserPreferences()
    }
  } catch (error) {
    console.error('更新偏好失败:', error)
  } finally {
    updatingPreferences.value = false
  }
}

const getBodyTypeText = (bodyType) => {
  const typeMap = {
    'pear': '梨形',
    'apple': '苹果型',
    'hourglass': '沙漏型',
    'rectangle': '矩形',
    'inverted_triangle': '倒三角'
  }
  return typeMap[bodyType] || bodyType
}

// 初始化编辑表单
const initEditForm = () => {
  if (userStore.userInfo) {
    Object.assign(editForm, {
      username: userStore.userInfo.username || '',
      email: userStore.userInfo.email || '',
      height: userStore.userInfo.height || null,
      weight: userStore.userInfo.weight || null,
      bust: userStore.userInfo.bust || null,
      waist: userStore.userInfo.waist || null,
      hips: userStore.userInfo.hips || null,
      bodyType: userStore.userInfo.body_type || ''
    })
  }
}

// 初始化偏好表单
const initPreferencesForm = () => {
  if (userStore.userPreferences) {
    Object.assign(preferencesForm, {
      preferred_styles: userStore.userPreferences.preferred_styles || '',
      preferred_colors: userStore.userPreferences.preferred_colors || '',
      preferred_seasons: userStore.userPreferences.preferred_seasons || '',
      preferred_occasions: userStore.userPreferences.preferred_occasions || '',
      budget_range: userStore.userPreferences.budget_range || '',
      brand_preferences: userStore.userPreferences.brand_preferences || ''
    })
  }
}

// 监听对话框显示
watch(showEditDialog, (newVal) => {
  if (newVal) {
    initEditForm()
  }
})

watch(showPreferencesDialog, (newVal) => {
  if (newVal) {
    initPreferencesForm()
  }
})

// 位置和天气相关
const locationInfo = ref(null)
const weatherInfo = ref(null)
const weatherLoading = ref(false)
const showLocationDialog = ref(false)
const manualCity = ref('')

// 获取天气图标
const getWeatherIcon = (weather) => {
  const weatherMap = {
    '晴': 'fas fa-sun',
    '多云': 'fas fa-cloud',
    '阴': 'fas fa-cloud',
    '雨': 'fas fa-cloud-rain',
    '雪': 'fas fa-snowflake',
    '雾': 'fas fa-smog',
    '霾': 'fas fa-smog'
  }
  return weatherMap[weather] || 'fas fa-cloud-sun'
}


// 手动设置位置
const handleSetLocation = async () => {
  if (!manualCity.value) {
    ElMessage.warning('请输入城市名称')
    return
  }
  
  weatherLoading.value = true
  try {
    const response = await weatherApi.getWeatherByCity(manualCity.value)
    weatherInfo.value = response.data
    locationInfo.value = {
      city: manualCity.value,
      province: '',
      district: ''
    }
    ElMessage.success('天气信息已更新')
    showLocationDialog.value = false
    manualCity.value = ''
  } catch (error) {
    console.error('获取天气失败:', error)
    ElMessage.error('获取天气信息失败: ' + (error.response?.data?.detail || error.message))
  } finally {
    weatherLoading.value = false
  }
}

// 刷新天气
const refreshWeather = async () => {
  if (!locationInfo.value || !locationInfo.value.city) {
    ElMessage.warning('请先设置位置')
    return
  }
  
  weatherLoading.value = true
  try {
    const response = await weatherApi.getWeatherByCity(locationInfo.value.city)
    weatherInfo.value = response.data
    ElMessage.success('天气信息已刷新')
  } catch (error) {
    console.error('获取天气失败:', error)
    ElMessage.error('获取天气信息失败: ' + (error.response?.data?.detail || error.message))
  } finally {
    weatherLoading.value = false
  }
}

onMounted(async () => {
  if (userStore.isLoggedIn) {
    await userStore.fetchUserInfo()
    await userStore.fetchUserPreferences()
  }
})
</script>

<style lang="scss" scoped>
.profile {
  min-height: 100vh;
  background: linear-gradient(135deg, #fff9f0 0%, #fefefe 100%);
  padding: 32px;
}

.page-header {
  text-align: center;
  margin-bottom: 40px;
  padding: 32px;
  background: linear-gradient(135deg, #ffd1dc 0%, #a8e6cf 100%);
  border-radius: 20px;
  box-shadow: 0 8px 24px rgba(168, 230, 207, 0.3);
  
  h1 {
    font-size: 42px;
    font-weight: 700;
    color: #5a5a5a;
    margin-bottom: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    
    i {
      color: #ffffff;
      margin-right: 12px;
      font-size: 42px;
    }
  }
  
  p {
    color: #6a6a6a;
    font-size: 20px;
    font-weight: 500;
  }
}

.page-content {
  max-width: 1200px;
  margin: 0 auto;
}

// 登录注册区域
.auth-section {
  background: linear-gradient(135deg, #ffffff 0%, #fff9f0 100%);
  border-radius: 24px;
  box-shadow: 0 8px 32px rgba(168, 230, 207, 0.2);
  padding: 40px;
  border: 2px solid #e8e8e8;
  
  .auth-tabs {
    :deep(.el-tabs__header) {
      margin-bottom: 32px;
    }
    
    :deep(.el-tabs__item) {
      font-size: 18px;
      font-weight: 600;
      padding: 0 24px;
    }
    
    :deep(.el-tabs__active-bar) {
      background: var(--primary-color, #a8e6cf);
    }
  }
}

.auth-form-container {
  max-width: 500px;
  margin: 0 auto;
}

.auth-form {
  .el-form-item {
    margin-bottom: 20px;
  }
  
  .form-options {
    display: flex;
    justify-content: space-between;
    align-items: center;
    width: 100%;
    
    .forgot-password {
      color: var(--primary-color, #a8e6cf);
      text-decoration: none;
      font-size: 14px;
      
      &:hover {
        text-decoration: underline;
      }
    }
  }
  
  .auth-button {
    width: 100%;
    height: 48px;
    font-size: 16px;
    font-weight: 600;
    background: linear-gradient(135deg, #a8e6cf 0%, #92d4bd 100%);
    border: none;
    border-radius: 8px;
    
    &:hover {
      background: linear-gradient(135deg, #92d4bd 0%, #7fc4aa 100%);
    }
  }
  
  .section-title {
    font-size: 16px;
    font-weight: 600;
    color: #5a5a5a;
    margin: 24px 0 16px;
    padding-bottom: 8px;
    border-bottom: 2px solid var(--primary-color, #a8e6cf);
  }
  
  .form-row {
    display: grid;
    gap: 16px;
    grid-template-columns: repeat(2, 1fr);
  }
  
  .form-row:has(.form-item-third) {
    grid-template-columns: repeat(3, 1fr);
  }
  
  .terms-link {
    color: var(--primary-color, #a8e6cf);
    text-decoration: none;
    
    &:hover {
      text-decoration: underline;
    }
  }
}

// 用户信息区域
.user-info-section {
  .info-cards {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 32px;
  }
  
  @media (max-width: 1200px) {
    .info-cards {
      grid-template-columns: repeat(2, 1fr);
    }
  }
  
  @media (max-width: 768px) {
    .info-cards {
      grid-template-columns: 1fr;
    }
  }
  
  .info-card {
    border-radius: 24px;
    border: 2px solid transparent;
    background: linear-gradient(135deg, #ffffff 0%, #fff9f0 100%);
    box-shadow: 0 8px 32px rgba(168, 230, 207, 0.2);
    transition: all 0.3s ease;
    padding: 8px;
    
    &:hover {
      transform: translateY(-6px);
      box-shadow: 0 12px 40px rgba(168, 230, 207, 0.35);
      border-color: #a8e6cf;
    }
    
    :deep(.el-card__header) {
      background: linear-gradient(135deg, #ffd1dc 0%, #a8e6cf 100%);
      border-radius: 20px 20px 0 0;
      padding: 24px 32px;
      border: none;
    }
    
    :deep(.el-card__body) {
      padding: 32px;
    }
    
    .card-header {
      display: flex;
      align-items: center;
      gap: 12px;
      font-size: 24px;
      font-weight: 700;
      color: #ffffff;
      
      i {
        color: #ffffff;
        font-size: 28px;
      }
    }
    
    .user-info {
      .info-item {
        display: flex;
        padding: 16px 0;
        border-bottom: 1px solid #e8e8e8;
        
        &:last-child {
          border-bottom: none;
        }
        
        label {
          font-weight: 600;
          color: #8a8a8a;
          min-width: 120px;
          font-size: 18px;
        }
        
        span {
          color: #5a5a5a;
          flex: 1;
          font-size: 18px;
          font-weight: 500;
        }
      }
      
      .info-divider {
        height: 1px;
        background: linear-gradient(90deg, transparent 0%, #ffd1dc 50%, transparent 100%);
        margin: 20px 0;
      }
      
      .info-section-title {
        font-size: 22px;
        font-weight: 700;
        color: #a8e6cf;
        margin: 24px 0 16px 0;
        padding-bottom: 12px;
        border-bottom: 3px solid #ffd1dc;
        display: flex;
        align-items: center;
        
        &::before {
          content: '';
          display: inline-block;
          width: 6px;
          height: 22px;
          background: linear-gradient(135deg, #ffd1dc 0%, #a8e6cf 100%);
          margin-right: 12px;
          border-radius: 3px;
        }
      }
    }
    
    .empty-preferences {
      padding: 40px 0;
    }
    
    .card-actions {
      margin-top: 32px;
      display: flex;
      gap: 16px;
      
      .el-button {
        flex: 1;
        height: 48px;
        font-size: 18px;
        font-weight: 600;
        border-radius: 12px;
        
        &.el-button--primary {
          background: linear-gradient(135deg, #a8e6cf 0%, #92d4bd 100%);
          border: none;
          
          &:hover {
            background: linear-gradient(135deg, #92d4bd 0%, #7fc4aa 100%);
          }
        }
        
        &.el-button--danger {
          background: linear-gradient(135deg, #ffb3c6 0%, #ff9bb8 100%);
          border: none;
          
          &:hover {
            background: linear-gradient(135deg, #ff9bb8 0%, #ff83a3 100%);
          }
        }
      }
    }
  }
}

.mr-1 {
  margin-right: 4px;
}

.mr-2 {
  margin-right: 8px;
}

.form-row-3d {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
  
  .form-item-3d {
    margin-bottom: 0;
  }
}

@media (max-width: 768px) {
  .auth-form {
    .form-row {
      grid-template-columns: 1fr !important;
    }
  }
  
  .form-row-3d {
    grid-template-columns: 1fr;
  }
}

// 天气卡片样式
.weather-card {
  .weather-content {
    min-height: 200px;
  }
  
  .weather-empty {
    text-align: center;
    padding: 40px 20px;
    
    p {
      color: #8a8a8a;
      font-size: 16px;
      margin-bottom: 20px;
    }
  }
  
  .weather-info {
    .location-section {
      margin-bottom: 24px;
      padding-bottom: 20px;
      border-bottom: 2px solid #f0f0f0;
      
      .location-display {
        display: flex;
        align-items: center;
        gap: 12px;
        
        .location-icon {
          font-size: 24px;
          color: #ffb3c6;
        }
        
        .location-text {
          flex: 1;
          
          .location-city {
            font-size: 20px;
            font-weight: 700;
            color: #5a5a5a;
            margin-bottom: 4px;
          }
          
          .location-detail {
            font-size: 14px;
            color: #8a8a8a;
          }
        }
      }
    }
    
    .weather-display {
      margin-bottom: 24px;
      
      .weather-main {
        display: flex;
        align-items: center;
        gap: 16px;
        padding: 20px;
        background: linear-gradient(135deg, #ffd1dc 0%, #a8e6cf 100%);
        border-radius: 16px;
        margin-bottom: 16px;
        
        .weather-temp {
          font-size: 48px;
          font-weight: 700;
          color: #ffffff;
          line-height: 1;
        }
        
        .weather-desc {
          flex: 1;
          
          .weather-type {
            font-size: 20px;
            font-weight: 600;
            color: #ffffff;
            margin-bottom: 4px;
          }
          
          .weather-range {
            font-size: 14px;
            color: rgba(255, 255, 255, 0.9);
          }
        }
        
        .weather-icon {
          font-size: 48px;
          color: rgba(255, 255, 255, 0.9);
        }
      }
      
      .weather-details {
        display: flex;
        gap: 24px;
        flex-wrap: wrap;
        
        .detail-item {
          display: flex;
          align-items: center;
          gap: 8px;
          color: #5a5a5a;
          font-size: 14px;
          
          i {
            color: #a8e6cf;
          }
        }
      }
    }
    
    .weather-actions {
      display: flex;
      justify-content: center;
      
      .el-button {
        background: linear-gradient(135deg, #a8e6cf 0%, #92d4bd 100%);
        border: none;
        color: #ffffff;
        font-weight: 600;
        
        &:hover {
          background: linear-gradient(135deg, #92d4bd 0%, #7fc4aa 100%);
        }
      }
    }
  }
}
</style>

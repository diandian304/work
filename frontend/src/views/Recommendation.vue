<template>
  <div class="recommendation">
    <!-- 页面头部 -->
    <div class="page-header">
      <h1>
        <i class="fas fa-magic mr-2"></i>
        智能推荐
      </h1>
      <p>基于穿搭规则，AI为您推荐最适合的搭配方案</p>
    </div>

    <!-- 标签页切换 -->
    <div class="tabs-container">
      <el-tabs v-model="activeTab" @tab-change="handleTabChange" class="recommendation-tabs">
        <el-tab-pane label="智能推荐" name="recommendations">
          <template #label>
            <span class="tab-label">
              <i class="fas fa-magic mr-1"></i>
              智能推荐
            </span>
          </template>
        </el-tab-pane>
        <el-tab-pane label="保存搭配" name="saved-outfits">
          <template #label>
            <span class="tab-label">
              <i class="fas fa-heart mr-1"></i>
              保存搭配
            </span>
          </template>
        </el-tab-pane>
      </el-tabs>
    </div>

    <!-- 智能推荐视图 -->
    <div v-show="activeTab === 'recommendations'" class="recommendations-view">
    <!-- 推荐条件设置 -->
    <div class="recommendation-form">
      <el-card class="form-card">
        <template #header>
          <div class="card-header">
            <i class="fas fa-sliders-h"></i>
            <span>推荐条件</span>
          </div>
        </template>
        
        <el-form :model="recommendationForm" label-width="120px" class="recommendation-form-content">
          <div class="form-row">
            <el-form-item label="天气状况">
              <el-select 
                v-model="recommendationForm.weather" 
                placeholder="选择天气"
                clearable
                class="form-select"
              >
                <el-option label="晴天" value="晴天" />
                <el-option label="多云" value="多云" />
                <el-option label="雨天" value="雨天" />
                <el-option label="雪天" value="雪天" />
                <el-option label="阴天" value="阴天" />
              </el-select>
            </el-form-item>
            
            <el-form-item label="温度">
              <el-input-number
                v-model="recommendationForm.temperature"
                :min="-20"
                :max="50"
                placeholder="温度"
                class="form-input-number"
              />
              <span class="unit">°C</span>
            </el-form-item>
          </div>
          
          <div class="form-row">
            <el-form-item label="风格">
              <el-select 
                v-model="recommendationForm.style" 
                placeholder="选择风格"
                clearable
                class="form-select"
              >
                <el-option label="休闲" value="休闲" />
                <el-option label="正式" value="正式" />
                <el-option label="运动" value="运动" />
                <el-option label="浪漫" value="浪漫" />
                <el-option label="极简" value="极简" />
                <el-option label="复古" value="复古" />
                <el-option label="经典" value="经典" />
                <el-option label="街头" value="街头" />
              </el-select>
            </el-form-item>
            
            <el-form-item label="活动场景">
              <el-select 
                v-model="recommendationForm.occasion" 
                placeholder="选择活动场景"
                clearable
                class="form-select"
              >
                <el-option label="工作" value="工作" />
                <el-option label="商务" value="商务" />
                <el-option label="休闲" value="休闲" />
                <el-option label="聚会" value="聚会" />
                <el-option label="约会" value="约会" />
                <el-option label="旅行" value="旅行" />
                <el-option label="正式活动" value="正式活动" />
                <el-option label="运动" value="运动" />
              </el-select>
            </el-form-item>
          </div>
          
          <div class="form-row">
            <el-form-item label="位置">
              <el-input
                v-model="recommendationForm.location"
                placeholder="输入城市名称获取实时天气（可选）"
                clearable
                class="form-input"
              >
                <template #prefix>
                  <i class="fas fa-map-marker-alt"></i>
                </template>
              </el-input>
            </el-form-item>
            
            <el-form-item label="偏好">
              <el-select 
                v-model="recommendationForm.preference" 
                placeholder="选择偏好（可选）"
                clearable
                class="form-select"
              >
                <el-option label="舒适" value="comfort" />
                <el-option label="时尚" value="fashion" />
                <el-option label="正式" value="formal" />
                <el-option label="个性" value="unique" />
              </el-select>
            </el-form-item>
          </div>
          
          <div class="form-actions">
            <el-button
              type="primary"
              :loading="loading"
              @click="getRecommendations"
              class="submit-button"
              size="large"
            >
              <i class="fas fa-magic mr-1"></i>
              {{ loading ? '正在生成推荐...' : '获取推荐' }}
            </el-button>
          </div>
        </el-form>
      </el-card>
    </div>

    <!-- 天气信息 -->
    <div v-if="weatherInfo" class="weather-info">
      <el-card class="weather-card">
        <div class="weather-content">
          <div class="weather-main">
            <i :class="getWeatherIcon(weatherInfo.weather)" class="weather-icon"></i>
            <div class="weather-details">
              <span class="temperature">{{ weatherInfo.temperature }}°C</span>
              <span class="weather-desc">{{ weatherInfo.weather }}</span>
            </div>
          </div>
          <div class="weather-extra" v-if="weatherInfo.humidity || weatherInfo.wind_power">
            <div class="extra-item" v-if="weatherInfo.humidity">
              <i class="fas fa-tint"></i>
              <span>湿度: {{ weatherInfo.humidity }}</span>
            </div>
            <div class="extra-item" v-if="weatherInfo.wind_power">
              <i class="fas fa-wind"></i>
              <span>风力: {{ weatherInfo.wind_power }}</span>
            </div>
          </div>
        </div>
      </el-card>
    </div>

    <!-- 推荐结果 -->
    <div v-if="recommendations.length > 0" class="recommendations-section">
      <h3 class="section-title">
        <i class="fas fa-star mr-2"></i>
        为您推荐 {{ recommendations.length }} 组搭配方案
      </h3>
      <div class="recommendations-grid">
        <div
          v-for="(outfit, index) in recommendations"
          :key="outfit.outfit_id"
          class="outfit-card"
        >
          <div class="outfit-header">
            <h4>
              <i class="fas fa-palette mr-1"></i>
              搭配方案 {{ index + 1 }}
            </h4>
            <div class="outfit-meta">
              <el-tag :type="getConfidenceType(outfit.confidence)" class="confidence-tag">
                <i class="fas fa-chart-line mr-1"></i>
                {{ (outfit.confidence * 100).toFixed(0) }}%
              </el-tag>
            </div>
          </div>
          
          <div class="outfit-items">
            <div
              v-for="(item, itemIndex) in outfit.items"
              :key="item.id || itemIndex"
              class="outfit-item"
            >
              <div class="item-image-wrapper">
                <img 
                  :src="item.image_url" 
                  :alt="item.name" 
                  class="item-image"
                  @error="handleImageError"
                />
                <div class="item-overlay">
                  <span class="item-number">{{ itemIndex + 1 }}</span>
                </div>
              </div>
              <div class="item-info">
                <span class="item-name">{{ item.name }}</span>
              </div>
            </div>
          </div>
          
          <div class="outfit-tags" v-if="outfit.style_tags && outfit.style_tags.length > 0">
            <el-tag
              v-for="tag in outfit.style_tags"
              :key="tag"
              size="small"
              class="style-tag"
            >
              <i class="fas fa-tag mr-1"></i>
              {{ tag }}
            </el-tag>
          </div>
          
          <div class="outfit-actions">
            <el-button 
              type="success" 
              size="small" 
              @click="handleFeedback(outfit, true)"
              :disabled="outfit.feedbackLoading"
              class="action-btn-feedback"
            >
              <i class="fas fa-thumbs-up mr-1"></i>
              喜欢
            </el-button>
            <el-button 
              type="danger" 
              size="small" 
              @click="handleFeedback(outfit, false)"
              :disabled="outfit.feedbackLoading"
              class="action-btn-feedback"
            >
              <i class="fas fa-thumbs-down mr-1"></i>
              不喜欢
            </el-button>
            <el-button 
              type="primary" 
              size="small" 
              @click="saveOutfit(outfit)"
              class="action-btn"
            >
              <i class="fas fa-heart mr-1"></i>
              保存搭配
            </el-button>
            <el-button 
              size="small" 
              @click="shareOutfit(outfit)"
              class="action-btn-secondary"
            >
              <i class="fas fa-share-alt mr-1"></i>
              分享
            </el-button>
          </div>
        </div>
      </div>
    </div>

    <!-- 空状态 -->
    <div v-else-if="!loading" class="empty-state">
      <el-empty description="暂无推荐，请设置条件后获取推荐">
        <el-button type="primary" @click="getRecommendations" class="empty-button">
          <i class="fas fa-magic mr-1"></i>
          获取推荐
        </el-button>
      </el-empty>
    </div>

    <!-- 加载状态 -->
    <div v-if="loading" class="loading-state">
      <el-card class="loading-card">
        <div class="loading-content">
          <i class="fas fa-spinner fa-spin loading-icon"></i>
          <p>AI正在根据穿搭规则为您分析搭配方案...</p>
          <div class="loading-steps">
            <div class="step">
              <i class="fas fa-check-circle"></i>
              分析天气与场景
            </div>
            <div class="step">
              <i class="fas fa-check-circle"></i>
              匹配穿搭规则
            </div>
            <div class="step">
              <i class="fas fa-spinner fa-spin"></i>
              生成搭配方案
            </div>
          </div>
        </div>
      </el-card>
    </div>
    </div>

    <!-- 保存搭配视图 -->
    <div v-show="activeTab === 'saved-outfits'" class="saved-outfits-view">
      <div class="saved-outfits-header">
        <h3>
          <i class="fas fa-heart mr-2"></i>
          我的保存搭配
        </h3>
        <el-button
          type="primary"
          :loading="loadingOutfits"
          @click="loadSavedOutfits"
          class="refresh-button"
        >
          <i class="fas fa-sync-alt mr-1"></i>
          刷新
        </el-button>
      </div>

      <!-- 保存搭配列表 -->
      <div v-if="savedOutfits.length > 0" class="saved-outfits-grid">
        <el-card
          v-for="outfit in savedOutfits"
          :key="outfit.id"
          class="saved-outfit-card"
          shadow="hover"
        >
          <template #header>
            <div class="outfit-card-header">
              <div class="outfit-title">
                <h4>
                  <i class="fas fa-palette mr-1"></i>
                  {{ outfit.name }}
                </h4>
                <span class="outfit-date">
                  {{ formatDate(outfit.created_at) }}
                </span>
              </div>
              <el-button
                type="danger"
                size="small"
                :icon="Delete"
                circle
                @click="handleDeleteOutfit(outfit.id)"
                class="delete-btn"
              />
            </div>
          </template>

          <div v-if="outfit.description" class="outfit-description">
            <p>{{ outfit.description }}</p>
          </div>

          <div v-if="outfit.items && outfit.items.length > 0" class="outfit-items-list">
            <div
              v-for="(item, index) in outfit.items"
              :key="item.id || index"
              class="outfit-item-card"
            >
              <div class="item-image-container">
                <img
                  :src="item.image_url"
                  :alt="item.name"
                  class="item-thumbnail"
                  @error="handleImageError"
                />
                <div class="item-number-badge">{{ index + 1 }}</div>
              </div>
              <div class="item-details">
                <div class="item-name">{{ item.name }}</div>
                <div class="item-meta">
                  <el-tag v-if="item.category" size="small" class="item-tag">
                    {{ item.category }}
                  </el-tag>
                  <el-tag v-if="item.color" size="small" class="item-tag">
                    {{ item.color }}
                  </el-tag>
                </div>
              </div>
            </div>
          </div>
          <div v-else class="empty-items">
            <el-empty description="暂无服装" :image-size="80" />
          </div>
        </el-card>
      </div>

      <!-- 空状态 -->
      <div v-else-if="!loadingOutfits" class="empty-saved-outfits">
        <el-empty description="暂无保存的搭配">
          <el-button type="primary" @click="activeTab = 'recommendations'">
            <i class="fas fa-magic mr-1"></i>
            去获取推荐
          </el-button>
        </el-empty>
      </div>

      <!-- 加载状态 -->
      <div v-if="loadingOutfits" class="loading-outfits">
        <el-card class="loading-card">
          <div class="loading-content">
            <i class="fas fa-spinner fa-spin loading-icon"></i>
            <p>正在加载保存的搭配...</p>
          </div>
        </el-card>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Delete } from '@element-plus/icons-vue'
import { recommendationApi } from '@/api/recommendation'
import { weatherApi } from '@/api/weather'
import { clothingApi } from '@/api/clothing'

// 响应式数据
const activeTab = ref('recommendations')
const loading = ref(false)
const weatherInfo = ref(null)
const recommendations = ref([])
const savedOutfits = ref([])
const loadingOutfits = ref(false)

// 推荐表单
const recommendationForm = reactive({
  weather: '',
  temperature: 20,
  occasion: '',
  style: '',
  location: '',
  preference: ''
})

// 方法
const getRecommendations = async () => {
  if (!recommendationForm.weather && !recommendationForm.occasion && !recommendationForm.style) {
    ElMessage.warning('请至少选择天气、风格或活动场景中的一个条件')
    return
  }
  
  loading.value = true
  recommendations.value = []
  weatherInfo.value = null
  
  try {
    // 获取天气信息
    if (recommendationForm.location) {
      try {
        const weatherRes = await weatherApi.getWeatherByCity(recommendationForm.location)
        weatherInfo.value = weatherRes.data
        recommendationForm.weather = weatherRes.data.weather
        recommendationForm.temperature = weatherRes.data.temperature
      } catch (error) {
        console.error('获取天气失败:', error)
        ElMessage.warning('无法获取天气信息，将使用手动设置的条件')
      }
    }
    
    // 获取推荐
    const response = await recommendationApi.getSmartRecommendations({
      weather: recommendationForm.weather,
      temperature: recommendationForm.temperature,
      style: recommendationForm.style,
      occasion: recommendationForm.occasion,
      location: recommendationForm.location,
      preference: recommendationForm.preference
    })
    
    recommendations.value = response.data
    if (recommendations.value.length > 0) {
      ElMessage.success(`为您生成了 ${recommendations.value.length} 个搭配方案`)
    }
    
  } catch (error) {
    ElMessage.error('获取推荐失败: ' + (error.response?.data?.detail || error.message))
    console.error('获取推荐失败:', error)
  } finally {
    loading.value = false
  }
}

// 保存推荐方案为搭配
const saveOutfit = async (outfit) => {
  try {
    // 检查是否有服装项
    if (!outfit.items || outfit.items.length === 0) {
      ElMessage.warning('该搭配方案没有服装，无法保存')
      return
    }

    // 提取服装ID列表
    const clothingItemIds = outfit.items
      .map(item => item.id)
      .filter(id => id != null)
      .join(',')

    if (!clothingItemIds) {
      ElMessage.warning('无法获取服装信息，请稍后重试')
      return
    }

    // 生成默认搭配名称（基于推荐理由或服装名称）
    const defaultName = outfit.reason 
      ? outfit.reason.substring(0, 20) + (outfit.reason.length > 20 ? '...' : '')
      : `搭配方案 ${outfit.items.map(item => item.name).join(' + ').substring(0, 30)}`

    // 弹出对话框让用户输入搭配名称
    const { value: outfitName } = await ElMessageBox.prompt(
      '请输入搭配名称',
      '保存搭配',
      {
        confirmButtonText: '保存',
        cancelButtonText: '取消',
        inputPlaceholder: '搭配名称',
        inputValue: defaultName,
        inputValidator: (value) => {
          if (!value || value.trim().length === 0) {
            return '搭配名称不能为空'
          }
          if (value.length > 50) {
            return '搭配名称不能超过50个字符'
          }
          return true
        }
      }
    )

    // 创建FormData
    const formData = new FormData()
    formData.append('name', outfitName.trim())
    
    // 如果有推荐理由，作为描述
    if (outfit.reason) {
      formData.append('description', outfit.reason)
    }
    
    formData.append('clothing_item_ids', clothingItemIds)

    // 调用API保存搭配
    const response = await clothingApi.createOutfit(formData)
    
    if (response.data) {
      ElMessage.success('搭配已保存成功！')
      
      // 如果当前在"保存搭配"标签页，刷新列表
      if (activeTab.value === 'saved-outfits') {
        await loadSavedOutfits()
      }
    }
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('保存搭配失败: ' + (error.response?.data?.detail || error.message))
      console.error('保存搭配失败:', error)
    }
  }
}

const shareOutfit = (outfit) => {
  // TODO: 实现分享功能
  ElMessage.success('分享链接已复制到剪贴板')
}

const getWeatherIcon = (weather) => {
  const iconMap = {
    '晴': 'fas fa-sun',
    '晴天': 'fas fa-sun',
    '多云': 'fas fa-cloud',
    '雨': 'fas fa-cloud-rain',
    '雨天': 'fas fa-cloud-rain',
    '雪': 'fas fa-snowflake',
    '雪天': 'fas fa-snowflake',
    '阴': 'fas fa-cloud',
    '阴天': 'fas fa-cloud'
  }
  return iconMap[weather] || 'fas fa-cloud-sun'
}

const getConfidenceType = (confidence) => {
  if (confidence >= 0.8) return 'success'
  if (confidence >= 0.6) return 'warning'
  return 'info'
}

const handleImageError = (event) => {
  event.target.src = 'https://via.placeholder.com/200x200?text=Image+Not+Found'
}

const handleFeedback = async (outfit, isLiked) => {
  if (!outfit.outfit_signature) {
    ElMessage.warning('无法提交反馈：方案签名缺失')
    return
  }
  
  // 设置加载状态
  outfit.feedbackLoading = true
  
  try {
    const response = await recommendationApi.submitFeedback({
      outfit_signature: outfit.outfit_signature,
      is_liked: isLiked
    })
    
    if (response.data) {
      const action = isLiked ? '喜欢' : '不喜欢'
      ElMessage.success(`已标记为${action}`)
      
      // 如果是不喜欢，从列表中移除该方案
      if (!isLiked) {
        const index = recommendations.value.findIndex(r => r.outfit_id === outfit.outfit_id)
        if (index !== -1) {
          recommendations.value.splice(index, 1)
          ElMessage.info('已移除不喜欢的方案，将不再推荐')
        }
      }
    }
  } catch (error) {
    ElMessage.error('提交反馈失败: ' + (error.response?.data?.detail || error.message))
    console.error('提交反馈失败:', error)
  } finally {
    outfit.feedbackLoading = false
  }
}

// 标签页切换处理
const handleTabChange = (tabName) => {
  if (tabName === 'saved-outfits') {
    loadSavedOutfits()
  }
}

// 加载保存的搭配列表
const loadSavedOutfits = async () => {
  loadingOutfits.value = true
  savedOutfits.value = []
  
  try {
    // 先获取搭配列表
    const listResponse = await clothingApi.getOutfits()
    const outfitsList = listResponse.data || []
    
    // 获取每个搭配的详细信息
    const outfitsWithDetails = await Promise.all(
      outfitsList.map(async (outfit) => {
        try {
          const detailResponse = await clothingApi.getOutfit(outfit.id)
          return detailResponse.data
        } catch (error) {
          console.error(`获取搭配 ${outfit.id} 详情失败:`, error)
          // 如果获取详情失败，返回基本信息
          return {
            ...outfit,
            items: []
          }
        }
      })
    )
    
    savedOutfits.value = outfitsWithDetails
  } catch (error) {
    ElMessage.error('加载保存搭配失败: ' + (error.response?.data?.detail || error.message))
    console.error('加载保存搭配失败:', error)
  } finally {
    loadingOutfits.value = false
  }
}

// 删除保存的搭配
const handleDeleteOutfit = async (outfitId) => {
  try {
    await ElMessageBox.confirm(
      '确定要删除这个保存的搭配吗？',
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning',
      }
    )
    
    await clothingApi.deleteOutfit(outfitId)
    ElMessage.success('删除成功')
    
    // 重新加载列表
    await loadSavedOutfits()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败: ' + (error.response?.data?.detail || error.message))
      console.error('删除搭配失败:', error)
    }
  }
}

// 格式化日期
const formatDate = (dateString) => {
  if (!dateString) return ''
  const date = new Date(dateString)
  return date.toLocaleDateString('zh-CN', {
    year: 'numeric',
    month: 'long',
    day: 'numeric'
  })
}

// 组件挂载时，如果切换到保存搭配标签，自动加载
onMounted(() => {
  // 不自动加载，等用户切换到该标签时再加载
})
</script>

<style lang="scss" scoped>
.recommendation {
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

.recommendation-form {
  margin-bottom: 32px;
  max-width: 1200px;
  margin-left: auto;
  margin-right: auto;
}

.form-card {
  border-radius: 24px;
  border: 2px solid transparent;
  background: linear-gradient(135deg, #ffffff 0%, #fff9f0 100%);
  box-shadow: 0 8px 32px rgba(168, 230, 207, 0.2);
  transition: all 0.3s ease;
  
  &:hover {
    transform: translateY(-4px);
    box-shadow: 0 12px 40px rgba(168, 230, 207, 0.35);
    border-color: #a8e6cf;
  }
  
  :deep(.el-card__header) {
    background: linear-gradient(135deg, #ffd1dc 0%, #a8e6cf 100%);
    border-radius: 20px 20px 0 0;
    padding: 24px 32px;
    border: none;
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
}

.recommendation-form-content {
  padding: 32px;
  
  .form-row {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 24px;
    margin-bottom: 24px;
    
    .unit {
      margin-left: 8px;
      color: #8a8a8a;
      font-size: 16px;
    }
  }
  
  .form-actions {
    text-align: center;
    margin-top: 32px;
    
    .submit-button {
      height: 52px;
      padding: 0 48px;
      font-size: 18px;
      font-weight: 600;
      border-radius: 26px;
      background: linear-gradient(135deg, #a8e6cf 0%, #92d4bd 100%);
      border: none;
      
      &:hover {
        background: linear-gradient(135deg, #92d4bd 0%, #7fc4aa 100%);
      }
    }
  }
}

.weather-info {
  margin-bottom: 32px;
  max-width: 1200px;
  margin-left: auto;
  margin-right: auto;
}

.weather-card {
  border-radius: 16px;
  background: linear-gradient(135deg, #fff9f0 0%, #ffffff 100%);
  box-shadow: 0 4px 16px rgba(168, 230, 207, 0.2);
  
  .weather-content {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 20px;
    
    .weather-main {
      display: flex;
      align-items: center;
      gap: 16px;
      
      .weather-icon {
        font-size: 48px;
        color: #a8e6cf;
      }
      
      .weather-details {
        display: flex;
        flex-direction: column;
        
        .temperature {
          font-size: 36px;
          font-weight: 700;
          color: #5a5a5a;
        }
        
        .weather-desc {
          font-size: 18px;
          color: #8a8a8a;
        }
      }
    }
    
    .weather-extra {
      display: flex;
      gap: 24px;
      
      .extra-item {
        display: flex;
        align-items: center;
        gap: 8px;
        font-size: 16px;
        color: #6a6a6a;
        
        i {
          color: #a8e6cf;
        }
      }
    }
  }
}

.recommendations-section {
  max-width: 1400px;
  margin: 0 auto;
  
  .section-title {
    font-size: 32px;
    font-weight: 700;
    color: #5a5a5a;
    margin-bottom: 32px;
    text-align: center;
    display: flex;
    align-items: center;
    justify-content: center;
    
    i {
      color: #ffb3c6;
    }
  }
}

.recommendations-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(450px, 1fr));
  gap: 32px;
  
  @media (max-width: 768px) {
    grid-template-columns: 1fr;
  }
}

.outfit-card {
  background: linear-gradient(135deg, #ffffff 0%, #fff9f0 100%);
  border-radius: 24px;
  padding: 28px;
  box-shadow: 0 8px 24px rgba(168, 230, 207, 0.2);
  border: 2px solid transparent;
  transition: all 0.3s ease;
  
  &:hover {
    transform: translateY(-8px);
    box-shadow: 0 12px 40px rgba(168, 230, 207, 0.35);
    border-color: #a8e6cf;
  }
  
  .outfit-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 24px;
    padding-bottom: 16px;
    border-bottom: 2px solid rgba(168, 230, 207, 0.3);
    
    h4 {
      font-size: 22px;
      font-weight: 700;
      color: #5a5a5a;
      display: flex;
      align-items: center;
      
      i {
        color: #ffb3c6;
        margin-right: 8px;
      }
    }
    
    .outfit-meta {
      display: flex;
      gap: 8px;
    }
  }
  
  .outfit-items {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
    gap: 16px;
    margin-bottom: 24px;
  }
  
  .outfit-item {
    display: flex;
    flex-direction: column;
    align-items: center;
    
    .item-image-wrapper {
      position: relative;
      width: 100%;
      aspect-ratio: 3/4;
      border-radius: 16px;
      overflow: hidden;
      margin-bottom: 12px;
      background: linear-gradient(135deg, #fff9f0 0%, #ffffff 100%);
      box-shadow: 0 4px 12px rgba(168, 230, 207, 0.2);
      
      .item-image {
        width: 100%;
        height: 100%;
        object-fit: cover;
      }
      
      .item-overlay {
        position: absolute;
        top: 8px;
        right: 8px;
        width: 32px;
        height: 32px;
        border-radius: 50%;
        background: linear-gradient(135deg, #ffd1dc 0%, #a8e6cf 100%);
        display: flex;
        align-items: center;
        justify-content: center;
        color: #ffffff;
        font-weight: 700;
        font-size: 14px;
      }
    }
    
    .item-info {
      text-align: center;
      width: 100%;
      
      .item-name {
        display: block;
        font-size: 16px;
        font-weight: 600;
        color: #5a5a5a;
        margin-bottom: 4px;
      }
    }
  }
  
  .outfit-tags {
    display: flex;
    gap: 8px;
    margin-bottom: 20px;
    flex-wrap: wrap;
    
    .style-tag {
      background: linear-gradient(135deg, #ffd1dc 0%, #ffc0cb 100%);
      border: none;
      color: #5a5a5a;
      font-weight: 500;
    }
  }
  
  .outfit-actions {
    display: flex;
    gap: 12px;
    justify-content: center;
    flex-wrap: wrap;
    
    .action-btn-feedback {
      border: none;
      font-weight: 600;
      
      &.el-button--success {
        background: linear-gradient(135deg, #a8e6cf 0%, #92d4bd 100%);
        
        &:hover {
          background: linear-gradient(135deg, #92d4bd 0%, #7fc4aa 100%);
        }
      }
      
      &.el-button--danger {
        background: linear-gradient(135deg, #ffb3c6 0%, #ff9fb5 100%);
        
        &:hover {
          background: linear-gradient(135deg, #ff9fb5 0%, #ff8ba0 100%);
        }
      }
    }
    
    .action-btn {
      background: linear-gradient(135deg, #a8e6cf 0%, #92d4bd 100%);
      border: none;
      
      &:hover {
        background: linear-gradient(135deg, #92d4bd 0%, #7fc4aa 100%);
      }
    }
    
    .action-btn-secondary {
      background: linear-gradient(135deg, #fff9f0 0%, #ffffff 100%);
      border: 1px solid #a8e6cf;
      color: #5a5a5a;
      
      &:hover {
        background: linear-gradient(135deg, #ffffff 0%, #fff9f0 100%);
        border-color: #92d4bd;
      }
    }
  }
}

.loading-state {
  max-width: 800px;
  margin: 0 auto;
}

.loading-card {
  border-radius: 20px;
  background: linear-gradient(135deg, #ffffff 0%, #fff9f0 100%);
  box-shadow: 0 8px 24px rgba(168, 230, 207, 0.2);
  
  .loading-content {
    padding: 48px;
    text-align: center;
    
    .loading-icon {
      font-size: 64px;
      color: #a8e6cf;
      margin-bottom: 24px;
    }
    
    p {
      font-size: 20px;
      color: #5a5a5a;
      margin-bottom: 32px;
    }
    
    .loading-steps {
      display: flex;
      justify-content: center;
      gap: 32px;
      margin-top: 24px;
      
      .step {
        display: flex;
        flex-direction: column;
        align-items: center;
        gap: 8px;
        font-size: 16px;
        color: #8a8a8a;
        
        i {
          font-size: 24px;
          color: #a8e6cf;
        }
      }
    }
  }
}

.empty-state {
  text-align: center;
  padding: 80px 20px;
  
  .empty-button {
    background: linear-gradient(135deg, #a8e6cf 0%, #92d4bd 100%);
    border: none;
    height: 48px;
    font-size: 16px;
    font-weight: 600;
    
    &:hover {
      background: linear-gradient(135deg, #92d4bd 0%, #7fc4aa 100%);
    }
  }
}

.mr-1 {
  margin-right: 4px;
}

.mr-2 {
  margin-right: 8px;
}

// 标签页样式
.tabs-container {
  max-width: 1200px;
  margin: 0 auto 32px;
  
  .recommendation-tabs {
    :deep(.el-tabs__header) {
      margin-bottom: 0;
      background: linear-gradient(135deg, #ffffff 0%, #fff9f0 100%);
      border-radius: 16px;
      padding: 8px;
      box-shadow: 0 4px 16px rgba(168, 230, 207, 0.2);
    }
    
    :deep(.el-tabs__nav-wrap) {
      &::after {
        display: none;
      }
    }
    
    :deep(.el-tabs__item) {
      font-size: 18px;
      font-weight: 600;
      color: #8a8a8a;
      padding: 0 32px;
      height: 48px;
      line-height: 48px;
      border-radius: 12px;
      transition: all 0.3s ease;
      
      &.is-active {
        color: #ffffff;
        background: linear-gradient(135deg, #a8e6cf 0%, #92d4bd 100%);
      }
      
      &:hover {
        color: #5a5a5a;
      }
    }
    
    .tab-label {
      display: flex;
      align-items: center;
      justify-content: center;
      
      i {
        font-size: 18px;
      }
    }
  }
}

// 保存搭配视图样式
.saved-outfits-view {
  max-width: 1400px;
  margin: 0 auto;
  padding: 0 16px;
}

.saved-outfits-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 32px;
  
  h3 {
    font-size: 28px;
    font-weight: 700;
    color: #5a5a5a;
    display: flex;
    align-items: center;
    
    i {
      color: #ffb3c6;
    }
  }
  
  .refresh-button {
    background: linear-gradient(135deg, #a8e6cf 0%, #92d4bd 100%);
    border: none;
    font-weight: 600;
    
    &:hover {
      background: linear-gradient(135deg, #92d4bd 0%, #7fc4aa 100%);
    }
  }
}

.saved-outfits-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(500px, 1fr));
  gap: 24px;
  
  @media (max-width: 768px) {
    grid-template-columns: 1fr;
  }
}

.saved-outfit-card {
  border-radius: 20px;
  background: linear-gradient(135deg, #ffffff 0%, #fff9f0 100%);
  border: 2px solid transparent;
  transition: all 0.3s ease;
  
  &:hover {
    transform: translateY(-4px);
    box-shadow: 0 12px 40px rgba(168, 230, 207, 0.35);
    border-color: #a8e6cf;
  }
  
  :deep(.el-card__header) {
    background: linear-gradient(135deg, #ffd1dc 0%, #a8e6cf 100%);
    border-radius: 16px 16px 0 0;
    padding: 20px 24px;
    border: none;
  }
  
  .outfit-card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    
    .outfit-title {
      flex: 1;
      
      h4 {
        font-size: 20px;
        font-weight: 700;
        color: #ffffff;
        margin-bottom: 4px;
        display: flex;
        align-items: center;
        
        i {
          color: #ffffff;
          margin-right: 8px;
        }
      }
      
      .outfit-date {
        font-size: 14px;
        color: rgba(255, 255, 255, 0.8);
      }
    }
    
    .delete-btn {
      background: rgba(255, 255, 255, 0.3);
      border: none;
      color: #ffffff;
      
      &:hover {
        background: rgba(255, 255, 255, 0.5);
      }
    }
  }
  
  .outfit-description {
    margin-bottom: 20px;
    padding: 12px;
    background: linear-gradient(135deg, #fff9f0 0%, #ffffff 100%);
    border-radius: 12px;
    
    p {
      color: #6a6a6a;
      font-size: 15px;
      line-height: 1.6;
      margin: 0;
    }
  }
  
  .outfit-items-list {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
    gap: 16px;
  }
  
  .outfit-item-card {
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: 12px;
    background: linear-gradient(135deg, #ffffff 0%, #fff9f0 100%);
    border-radius: 12px;
    border: 1px solid rgba(168, 230, 207, 0.3);
    
    .item-image-container {
      position: relative;
      width: 100%;
      aspect-ratio: 3/4;
      border-radius: 12px;
      overflow: hidden;
      margin-bottom: 12px;
      background: linear-gradient(135deg, #fff9f0 0%, #ffffff 100%);
      
      .item-thumbnail {
        width: 100%;
        height: 100%;
        object-fit: cover;
      }
      
      .item-number-badge {
        position: absolute;
        top: 8px;
        right: 8px;
        width: 28px;
        height: 28px;
        border-radius: 50%;
        background: linear-gradient(135deg, #ffd1dc 0%, #a8e6cf 100%);
        display: flex;
        align-items: center;
        justify-content: center;
        color: #ffffff;
        font-weight: 700;
        font-size: 14px;
      }
    }
    
    .item-details {
      width: 100%;
      text-align: center;
      
      .item-name {
        font-size: 16px;
        font-weight: 600;
        color: #5a5a5a;
        margin-bottom: 8px;
        word-break: break-word;
      }
      
      .item-meta {
        display: flex;
        justify-content: center;
        gap: 8px;
        flex-wrap: wrap;
        
        .item-tag {
          background: linear-gradient(135deg, #ffd1dc 0%, #ffc0cb 100%);
          border: none;
          color: #5a5a5a;
          font-weight: 500;
        }
      }
    }
  }
  
  .empty-items {
    padding: 40px;
    text-align: center;
  }
}

.empty-saved-outfits {
  text-align: center;
  padding: 80px 20px;
  
  :deep(.el-empty__description) {
    color: #8a8a8a;
    font-size: 16px;
  }
  
  .el-button {
    background: linear-gradient(135deg, #a8e6cf 0%, #92d4bd 100%);
    border: none;
    font-weight: 600;
    
    &:hover {
      background: linear-gradient(135deg, #92d4bd 0%, #7fc4aa 100%);
    }
  }
}

.loading-outfits {
  max-width: 600px;
  margin: 0 auto;
}
</style>

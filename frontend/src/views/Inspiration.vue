<template>
  <div class="inspiration">
    <div class="page-header">
      <h1>
        <i class="fas fa-palette mr-2"></i>
        穿搭灵感
      </h1>
      <p>发现你的专属风格，探索无限穿搭可能</p>
    </div>
    
    <div class="page-content">
      <!-- 标签页切换 -->
      <el-tabs v-model="activeTab" class="inspiration-tabs">
        <!-- 风格测试标签页 -->
        <el-tab-pane label="风格测试" name="quiz">
          <div class="quiz-container">
            <!-- 测试说明 -->
            <div v-if="!quizStarted && !quizResult" class="quiz-intro">
              <el-card class="intro-card">
                <div class="intro-content">
                  <i class="fas fa-question-circle intro-icon"></i>
                  <h2>发现你的穿搭风格</h2>
                  <p>通过5道趣味测试题，了解你的专属穿搭风格</p>
                  <p class="intro-hint">请根据你的第一感觉选择最符合你的选项</p>
                  <el-button type="primary" size="large" @click="startQuiz" class="start-btn">
                    <i class="fas fa-play mr-1"></i>
                    开始测试
                  </el-button>
                </div>
              </el-card>
            </div>

            <!-- 测试题目 -->
            <div v-if="quizStarted && !quizResult" class="quiz-questions">
              <el-card class="question-card">
                <div class="question-header">
                  <div class="question-progress">
                    <span>第 {{ currentQuestion + 1 }} 题 / 共 5 题</span>
                    <el-progress 
                      :percentage="((currentQuestion + 1) / 5) * 100" 
                      :stroke-width="8"
                      :show-text="false"
                      class="progress-bar"
                    />
                  </div>
                </div>

                <div class="question-content">
                  <h3 class="question-title">{{ questions[currentQuestion].question }}</h3>
                  
                  <div class="options-list">
                    <div
                      v-for="(option, index) in questions[currentQuestion].options"
                      :key="index"
                      class="option-item"
                      :class="{ 'selected': selectedAnswers[currentQuestion] === index }"
                      @click="selectAnswer(index)"
                    >
                      <div class="option-label">
                        <span class="option-letter">{{ String.fromCharCode(65 + index) }})</span>
                        <span class="option-text">{{ option }}</span>
                      </div>
                      <i 
                        v-if="selectedAnswers[currentQuestion] === index" 
                        class="fas fa-check-circle option-check"
                      ></i>
                    </div>
                  </div>

                  <div class="question-actions">
                    <el-button 
                      v-if="currentQuestion > 0" 
                      @click="prevQuestion"
                      class="nav-btn"
                    >
                      <i class="fas fa-arrow-left mr-1"></i>
                      上一题
                    </el-button>
                    <el-button 
                      type="primary" 
                      @click="nextQuestion"
                      :disabled="selectedAnswers[currentQuestion] === null"
                      class="nav-btn"
                    >
                      {{ currentQuestion === 4 ? '查看结果' : '下一题' }}
                      <i class="fas fa-arrow-right ml-1"></i>
                    </el-button>
                  </div>
                </div>
              </el-card>
            </div>

            <!-- 测试结果 -->
            <div v-if="quizResult" class="quiz-result">
              <el-card class="result-card">
                <div class="result-header">
                  <i :class="resultIcon" class="result-icon"></i>
                  <h2>你的穿搭风格是</h2>
                  <div class="result-style-name">{{ quizResult.styleName }}</div>
                </div>

                <div class="result-content">
                  <div class="result-description">
                    <p>{{ quizResult.description }}</p>
                  </div>

                  <div class="result-features">
                    <h4>适合你的单品</h4>
                    <div class="features-list">
                      <el-tag
                        v-for="(item, index) in quizResult.items"
                        :key="index"
                        class="feature-tag"
                      >
                        <i class="fas fa-check mr-1"></i>
                        {{ item }}
                      </el-tag>
                    </div>
                  </div>
                </div>

                <div class="result-actions">
                  <el-button type="primary" @click="restartQuiz" class="restart-btn">
                    <i class="fas fa-redo mr-1"></i>
                    重新测试
                  </el-button>
                  <el-button @click="shareResult" class="share-btn">
                    <i class="fas fa-share-alt mr-1"></i>
                    分享结果
                  </el-button>
                </div>
              </el-card>
            </div>
          </div>
        </el-tab-pane>

        <!-- 图片分析标签页 -->
        <el-tab-pane label="图片分析" name="analysis">
          <div class="analysis-container">
            <!-- 图片上传区域 -->
            <el-card class="upload-card">
              <template #header>
                <div class="card-header">
                  <i class="fas fa-upload"></i>
                  <span>上传灵感图片</span>
                </div>
              </template>
              
              <div class="upload-area">
                <el-upload
                  class="upload-dragger"
                  drag
                  :auto-upload="false"
                  :on-change="handleFileChange"
                  :before-upload="beforeUpload"
                  accept="image/*"
                  :show-file-list="false"
                >
                  <div v-if="!uploadedImage" class="upload-placeholder">
                    <i class="fas fa-cloud-upload-alt upload-icon"></i>
                    <div class="upload-text">
                      <p>点击或拖拽上传图片</p>
                      <p class="upload-hint">支持 JPG、PNG 格式，大小不超过 10MB</p>
                    </div>
                  </div>
                  <div v-else class="uploaded-image">
                    <img :src="uploadedImage" alt="上传的图片" />
                    <div class="image-overlay" @click.stop>
                      <el-button type="primary" @click.stop="analyzeImage" :loading="analyzing">
                        <i class="fas fa-magic mr-1"></i>
                        分析图片
                      </el-button>
                      <el-button @click.stop="removeImage">
                        <i class="fas fa-trash mr-1"></i>
                        重新选择
                      </el-button>
                    </div>
                  </div>
                </el-upload>
              </div>
            </el-card>

            <!-- 分析结果 -->
            <div v-if="analysisResult" class="analysis-result">
              <el-card>
                <template #header>
                  <div class="card-header">
                    <i class="fas fa-eye"></i>
                    <span>AI分析结果</span>
                  </div>
                </template>
                
                <div class="analysis-content">
                  <div class="analysis-item">
                    <h4>服装类型</h4>
                    <div class="category-edit-container">
                      <el-tag 
                        v-if="!editingCategory" 
                        :type="getCategoryType(analysisResult.detailed_category || analysisResult.category)"
                      >
                        {{ getCategoryName(analysisResult.detailed_category || analysisResult.category) }}
                      </el-tag>
                      <el-select
                        v-else
                        v-model="editedCategory"
                        placeholder="选择服装类型"
                        size="small"
                        style="width: 150px"
                      >
                        <el-option label="上衣" value="top" />
                        <el-option label="裤子" value="bottom" />
                        <el-option label="裙子" value="dress" />
                        <el-option label="外套" value="outerwear" />
                        <el-option label="鞋子" value="shoes" />
                        <el-option label="配饰" value="accessories" />
                        <el-option label="短袖" value="short_sleeve" />
                      </el-select>
                      <el-button
                        v-if="!editingCategory"
                        type="text"
                        size="small"
                        @click="startEditCategory"
                        class="edit-category-btn"
                      >
                        <i class="fas fa-edit mr-1"></i>
                        手动填写
                      </el-button>
                      <div v-else class="edit-actions">
                        <el-button
                          type="primary"
                          size="small"
                          @click="saveCategoryEdit"
                        >
                          保存
                        </el-button>
                        <el-button
                          size="small"
                          @click="cancelCategoryEdit"
                        >
                          取消
                        </el-button>
                      </div>
                    </div>
                  </div>
                  
                  <div class="analysis-item">
                    <h4>颜色</h4>
                    <div class="color-info">
                      <div 
                        class="color-preview" 
                        :style="{ backgroundColor: getColorValue(analysisResult.color) }"
                      ></div>
                      <span>{{ getColorName(analysisResult.color) }}</span>
                    </div>
                  </div>
                  
                  <div class="analysis-item">
                    <h4>风格</h4>
                    <el-tag :type="getStyleType(analysisResult.style)">
                      {{ analysisResult.style }}
                    </el-tag>
                  </div>
                  
                  <div class="analysis-item">
                    <h4>材质</h4>
                    <span>{{ analysisResult.material || '未知' }}</span>
                  </div>
                  
                  <div class="analysis-item">
                    <h4>图案</h4>
                    <span>{{ analysisResult.pattern || '纯色' }}</span>
                  </div>
                  
                  <div class="analysis-item">
                    <h4>材质</h4>
                    <span>{{ getMaterialName(analysisResult.material) || '未知' }}</span>
                  </div>
                  
                  <div class="analysis-item">
                    <h4>置信度</h4>
                    <el-progress 
                      :percentage="getConfidencePercentage(analysisResult.confidence)" 
                      :color="getConfidenceColor(getConfidenceValue(analysisResult.confidence))"
                    />
                  </div>
                </div>
              </el-card>
            </div>

            <!-- 推荐搭配 -->
            <div v-if="recommendations.length > 0" class="recommendations">
              <h3>推荐搭配</h3>
              <div class="recommendations-grid">
                <div 
                  v-for="(outfit, index) in recommendations" 
                  :key="outfit.outfit_id" 
                  class="outfit-card"
                >
                  <div class="outfit-header">
                    <h4>搭配方案 {{ index + 1 }}</h4>
                    <div class="header-right">
                      <el-button 
                        type="text" 
                        size="small" 
                        @click="refreshOutfit(index)"
                        :loading="refreshingIndex === index"
                        :disabled="refreshingIndex === index"
                        class="refresh-btn"
                      >
                        <i v-if="refreshingIndex !== index" class="fas fa-sync-alt mr-1"></i>
                        换一换
                      </el-button>
                      <el-button 
                        type="text" 
                        size="small" 
                        @click="refreshAllRecommendations"
                        :loading="refreshingAll"
                        :disabled="refreshingAll || !analysisResult"
                        class="refresh-all-btn"
                      >
                        <i v-if="!refreshingAll" class="fas fa-redo mr-1"></i>
                        刷新
                      </el-button>
                      <el-tag :type="getConfidenceType(outfit.confidence)">
                        置信度: {{ Math.round(outfit.confidence * 100) }}%
                      </el-tag>
                    </div>
                  </div>
                  
                  <div class="outfit-reason">
                    <h5>推荐理由</h5>
                    <p>{{ outfit.reason }}</p>
                  </div>
                  
                  <div class="outfit-actions">
                    <el-button type="primary" @click="saveOutfit(outfit)">
                      <i class="fas fa-star mr-1"></i>
                      保存搭配
                    </el-button>
                    <el-button @click="shareOutfit(outfit)">
                      <i class="fas fa-share-alt mr-1"></i>
                      分享
                    </el-button>
                  </div>
                </div>
              </div>
            </div>

            <!-- 空状态 -->
            <div v-else-if="!analyzing && !analysisResult" class="empty-state">
              <el-empty description="请上传图片开始分析" />
            </div>

            <!-- 加载状态 -->
            <div v-if="analyzing" class="loading-state">
              <el-card>
                <div class="loading-content">
                  <i class="fas fa-spinner fa-spin loading-icon"></i>
                  <p>AI正在分析您的图片...</p>
                  <p class="loading-hint">这可能需要几秒钟时间</p>
                </div>
              </el-card>
            </div>
          </div>
        </el-tab-pane>

        <!-- 时尚顾问标签页 -->
        <el-tab-pane label="时尚顾问" name="advisor">
          <div class="advisor-container">
            <el-card class="advisor-card">
              <template #header>
                <div class="card-header">
                  <i class="fas fa-user-tie"></i>
                  <span>AI时尚顾问</span>
                </div>
              </template>
              <div class="advisor-content">
                <iframe
                  src="http://127.0.0.1/chatbot/KaNMZgpeF8MN3IUS"
                  style="width: 100%; height: 100%; min-height: 700px"
                  frameborder="0"
                  allow="microphone"
                  class="advisor-iframe"
                ></iframe>
              </div>
            </el-card>
          </div>
        </el-tab-pane>
      </el-tabs>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { ElMessage } from 'element-plus'
import { recommendationApi } from '@/api/recommendation'

// 标签页
const activeTab = ref('quiz')

// ========== 风格测试相关 ==========
const quizStarted = ref(false)
const currentQuestion = ref(0)
const selectedAnswers = ref([null, null, null, null, null])
const quizResult = ref(null)

// 测试题目
const questions = [
  {
    question: '当你打开衣柜，看到最多的单品是什么颜色？',
    options: [
      '黑、白、灰、驼色、海军蓝等中性色',
      '颜色统一，几乎全是某一种中性色（如全黑或全白）',
      '印花、刺绣、或者大地色、宝石色等充满故事感的颜色',
      '当季流行色、Logo款或鲜艳的亮色'
    ]
  },
  {
    question: '周末你最向往的穿着感受是？',
    options: [
      '优雅、得体，像随时能去喝个下午茶',
      '舒适、有空间感，衣服像自己的第二层皮肤',
      '自由、浪漫、有层次，能体现个人故事和情怀',
      '潮酷、有态度，能彰显个性和活力'
    ]
  },
  {
    question: '购买衣服时，你最看重什么？',
    options: [
      '剪裁合身，面料优质，能穿很多年',
      '设计感和面料质感，线条简洁有建筑感',
      '独特的图案、细节（如蕾丝、流苏）和背后的文化',
      '品牌联名、明星同款或潮流趋势'
    ]
  },
  {
    question: '你的朋友通常会如何形容你的气质？',
    options: [
      '优雅、大方、有亲和力',
      '清冷、独立、有高级感',
      '文艺、浪漫、有神秘感',
      '自信、大胆、有活力'
    ]
  },
  {
    question: '你衣橱里最多的配饰是？',
    options: [
      '珍珠项链、精致腕表、质感好的丝巾',
      '设计简洁的金属饰品、无Logo的纯色包包',
      '宽檐帽、层叠的项链、民族风耳环',
      '棒球帽、链条项链、限量款运动鞋'
    ]
  }
]

// 风格结果映射
const styleResults = {
  A: {
    styleName: '经典风格',
    icon: 'fas fa-gem',
    description: '你的穿搭哲学是"少而精"。你追求的是在低调中展现非凡的品味与质感。适合你的衣橱充满了像白衬衫、卡其色风衣、小黑裙、品质精良的西装和羊绒衫这样的永恒单品。你的风格超越了潮流，历久弥新。',
    items: ['白衬衫', '卡其色风衣', '小黑裙', '品质西装', '羊绒衫', '珍珠项链', '精致腕表', '质感丝巾']
  },
  B: {
    styleName: '极简风格',
    icon: 'fas fa-minimize',
    description: '你信奉"减去所有不必要的，直到本质显露"。你关注服装本身的结构、剪裁和材质肌理。全黑、全白或统一色调的造型是你的拿手好戏。对你而言，高级感来自于留白和克制，而非装饰。',
    items: ['全黑/全白单品', '简洁剪裁', '优质面料', '无Logo包包', '金属饰品', '建筑感设计']
  },
  C: {
    styleName: '复古/波西米亚风格',
    icon: 'fas fa-feather',
    description: '你是一个浪漫的讲述者，穿衣是你表达自我与冒险的方式。你拒绝千篇一律，热爱从历史、文化和自然中汲取灵感。印花长裙、流苏、刺绣和层叠穿搭是你的标志。你的衣橱充满了故事和手工艺的温度。',
    items: ['印花长裙', '流苏单品', '刺绣元素', '宽檐帽', '层叠项链', '民族风耳环', '大地色系', '宝石色']
  },
  D: {
    styleName: '街头潮流风格',
    icon: 'fas fa-fire',
    description: '你的穿搭就是你的态度宣言！你充满活力，紧跟甚至引领潮流。Oversized的卫衣、限量款球鞋、棒球帽和联名款是你的战袍。你善于混搭，不惧色彩，用服装展示你的身份认同和文化态度。',
    items: ['Oversized卫衣', '限量款球鞋', '棒球帽', '联名款', '链条项链', '潮流配饰', '亮色单品']
  }
}

// 开始测试
const startQuiz = () => {
  quizStarted.value = true
  currentQuestion.value = 0
  selectedAnswers.value = [null, null, null, null, null]
  quizResult.value = null
}

// 选择答案
const selectAnswer = (index) => {
  selectedAnswers.value[currentQuestion.value] = index
}

// 上一题
const prevQuestion = () => {
  if (currentQuestion.value > 0) {
    currentQuestion.value--
  }
}

// 下一题
const nextQuestion = () => {
  if (selectedAnswers.value[currentQuestion.value] === null) {
    ElMessage.warning('请选择一个答案')
    return
  }
  
  if (currentQuestion.value < 4) {
    currentQuestion.value++
  } else {
    calculateResult()
  }
}

// 计算结果
const calculateResult = () => {
  // 统计每个选项的数量
  const counts = { A: 0, B: 0, C: 0, D: 0 }
  selectedAnswers.value.forEach((answer) => {
    if (answer !== null) {
      const option = String.fromCharCode(65 + answer)
      counts[option]++
    }
  })
  
  // 找出最多的选项
  const maxCount = Math.max(...Object.values(counts))
  const maxOptions = Object.keys(counts).filter(key => counts[key] === maxCount)
  
  // 如果选项均衡，返回混搭风格
  if (maxOptions.length > 1 || maxCount <= 1) {
    quizResult.value = {
      styleName: '混搭风格',
      icon: 'fas fa-palette',
      description: '恭喜你！你是一位穿搭的"创作者"，不愿被单一风格定义。你擅长在不同风格的单品间找到色彩的共性或材质的联系，创造出独一无二的、专属于你的个人风格。请继续大胆探索吧！',
      items: ['多风格单品', '创意混搭', '个性化配饰', '独特组合']
    }
  } else {
    // 返回对应风格
    const dominantStyle = maxOptions[0]
    quizResult.value = styleResults[dominantStyle]
  }
  
  quizStarted.value = false
}

// 重新测试
const restartQuiz = () => {
  quizStarted.value = false
  currentQuestion.value = 0
  selectedAnswers.value = [null, null, null, null, null]
  quizResult.value = null
}

// 分享结果
const shareResult = () => {
  const text = `我的穿搭风格是：${quizResult.value.styleName}\n${quizResult.value.description}`
  if (navigator.clipboard) {
    navigator.clipboard.writeText(text).then(() => {
      ElMessage.success('结果已复制到剪贴板')
    })
  } else {
    ElMessage.info('分享功能：' + text)
  }
}

// 结果图标
const resultIcon = computed(() => {
  return quizResult.value?.icon || 'fas fa-star'
})

// ========== 图片分析相关 ==========
const uploadedImage = ref('')
const uploadedFile = ref(null)
const analyzing = ref(false)
const analysisResult = ref(null)
const recommendations = ref([])
const refreshingIndex = ref(null) // 正在刷新的搭配方案索引
const refreshingAll = ref(false) // 正在刷新所有推荐
const imageHash = ref('') // 当前图片的哈希值

// 手动编辑分类相关
const editingCategory = ref(false)
const editedCategory = ref('')

// 处理文件选择
const handleFileChange = (file) => {
  const reader = new FileReader()
  reader.onload = (e) => {
    uploadedImage.value = e.target.result
    uploadedFile.value = file.raw
  }
  reader.readAsDataURL(file.raw)
}

// 上传前验证
const beforeUpload = (file) => {
  const isImage = file.type.startsWith('image/')
  const isLt10M = file.size / 1024 / 1024 < 10

  if (!isImage) {
    ElMessage.error('只能上传图片文件!')
    return false
  }
  if (!isLt10M) {
    ElMessage.error('图片大小不能超过 10MB!')
    return false
  }
  return true
}

// 移除图片
const removeImage = () => {
  uploadedImage.value = ''
  uploadedFile.value = null
  analysisResult.value = null
  recommendations.value = []
  imageHash.value = '' // 清除图片哈希值
}

// 分析图片并获取推荐
const analyzeImage = async () => {
  if (!uploadedFile.value) {
    ElMessage.warning('请先上传图片')
    return
  }

  analyzing.value = true
  analysisResult.value = null
  recommendations.value = []

  try {
    const formData = new FormData()
    formData.append('file', uploadedFile.value)

    // 调用新的接口：分析图片并获取推荐
    const response = await recommendationApi.analyzeAndRecommendFromImage(formData)
    
    if (response.data) {
      // 设置分析结果
      analysisResult.value = response.data.analysis
      
      // 保存图片哈希值（用于后续保存纠正记录）
      if (response.data.image_hash) {
        imageHash.value = response.data.image_hash
      }
      
      // 设置推荐结果
      if (response.data.recommendations && response.data.recommendations.length > 0) {
        recommendations.value = response.data.recommendations
        ElMessage.success(`分析完成！为您找到了 ${recommendations.value.length} 个搭配方案`)
      } else {
        ElMessage.info('分析完成，但未找到匹配的搭配方案')
      }
    }
  } catch (error) {
    console.error('分析失败:', error)
    ElMessage.error('图片分析失败: ' + (error.response?.data?.detail || error.message))
  } finally {
    analyzing.value = false
  }
}

// 保存搭配
const saveOutfit = async (outfit) => {
  try {
    ElMessage.success('搭配已保存到收藏')
  } catch (error) {
    console.error('保存失败:', error)
    ElMessage.error('保存失败')
  }
}

// 分享搭配
const shareOutfit = (outfit) => {
  ElMessage.info('分享功能开发中')
}

// 开始编辑分类
const startEditCategory = () => {
  editingCategory.value = true
  editedCategory.value = analysisResult.value.detailed_category || analysisResult.value.category || 'top'
}

// 保存分类编辑
const saveCategoryEdit = async () => {
  if (!editedCategory.value) {
    ElMessage.warning('请选择服装类型')
    return
  }
  
  // 更新分析结果
  if (analysisResult.value) {
    const originalCategory = analysisResult.value.category
    const originalDetailedCategory = analysisResult.value.detailed_category
    
    analysisResult.value.category = editedCategory.value
    analysisResult.value.detailed_category = editedCategory.value
    
    // 保存纠正记录到后端（用于学习）
    if (imageHash.value) {
      try {
        await recommendationApi.saveClassificationCorrection({
          image_hash: imageHash.value,
          corrected_category: editedCategory.value,
          corrected_detailed_category: editedCategory.value,
          original_category: originalCategory,
          original_detailed_category: originalDetailedCategory
        })
        ElMessage.success('分类已更新并保存，系统已记住您的选择')
      } catch (error) {
        console.error('保存纠正记录失败:', error)
        // 即使保存失败，也继续更新本地显示
        ElMessage.success('分类已更新')
      }
    } else {
      ElMessage.success('分类已更新')
    }
  }
  
  editingCategory.value = false
  
  // 自动刷新推荐
  refreshAllRecommendations()
}

// 取消分类编辑
const cancelCategoryEdit = () => {
  editingCategory.value = false
  editedCategory.value = ''
}

// 刷新所有推荐（基于当前分析结果）
const refreshAllRecommendations = async () => {
  if (!analysisResult.value) {
    ElMessage.warning('请先分析图片')
    return
  }

  refreshingAll.value = true

  try {
    // 构建分析数据
    const analysisData = {
      category: analysisResult.value.category || analysisResult.value.detailed_category || 'top',
      detailed_category: analysisResult.value.detailed_category || analysisResult.value.category || 'top',
      color: analysisResult.value.color || 'unknown',
      style: analysisResult.value.style || 'casual',
      material: analysisResult.value.material || 'unknown',
      pattern: analysisResult.value.pattern || 'solid'
    }

    // 调用刷新接口
    const response = await recommendationApi.refreshRecommendationsFromAnalysis(analysisData)
    
    if (response.data && response.data.length > 0) {
      recommendations.value = response.data
      ElMessage.success('推荐已刷新')
    } else {
      ElMessage.warning('未找到新的搭配方案')
    }
  } catch (error) {
    console.error('刷新失败:', error)
    ElMessage.error('刷新失败: ' + (error.response?.data?.detail || error.message))
  } finally {
    refreshingAll.value = false
  }
}

// 刷新单个搭配方案
const refreshOutfit = async (index) => {
  if (!uploadedFile.value || !analysisResult.value) {
    ElMessage.warning('请先上传并分析图片')
    return
  }

  refreshingIndex.value = index

  try {
    const formData = new FormData()
    formData.append('file', uploadedFile.value)

    // 重新调用API获取新的推荐
    const response = await recommendationApi.analyzeAndRecommendFromImage(formData)
    
    if (response.data && response.data.recommendations && response.data.recommendations.length > 0) {
      // 从新的推荐列表中随机选择一个来替换当前索引的推荐
      const newRecommendations = response.data.recommendations
      const randomIndex = Math.floor(Math.random() * newRecommendations.length)
      const newOutfit = newRecommendations[randomIndex]
      
      // 替换当前索引的推荐
      recommendations.value[index] = newOutfit
      
      ElMessage.success('已为您更换新的搭配方案')
    } else {
      ElMessage.warning('未找到新的搭配方案')
    }
  } catch (error) {
    console.error('刷新失败:', error)
    ElMessage.error('刷新失败: ' + (error.response?.data?.detail || error.message))
  } finally {
    refreshingIndex.value = null
  }
}

// 获取分类标签类型
const getCategoryType = (category) => {
  const typeMap = {
    'top': 'primary',
    'bottom': 'success',
    'dress': 'warning',
    'outerwear': 'info',
    'shoes': 'danger',
    'accessories': '',
    'short_sleeve': 'primary'  // 短袖使用与上衣相同的标签类型
  }
  return typeMap[category?.toLowerCase()] || ''
}

// 获取风格标签类型
const getStyleType = (style) => {
  const typeMap = {
    'casual': 'success',
    'formal': 'primary',
    'sporty': 'warning',
    'romantic': 'danger',
    'minimalist': 'info',
    'vintage': ''
  }
  return typeMap[style] || ''
}

// 获取颜色值
const getColorValue = (colorName) => {
  const colorMap = {
    'red': '#ff4757',
    'blue': '#3742fa',
    'green': '#2ed573',
    'yellow': '#ffa502',
    'black': '#2f3542',
    'white': '#ffffff',
    'gray': '#747d8c',
    'brown': '#8b4513',
    'pink': '#ff69b4',
    'purple': '#9c88ff'
  }
  return colorMap[colorName] || '#f1f2f6'
}

// 获取置信度值（处理可能是对象或数字的情况）
const getConfidenceValue = (confidence) => {
  if (typeof confidence === 'number') {
    return confidence
  }
  if (typeof confidence === 'object' && confidence !== null) {
    // 如果是对象，取category或第一个值
    return confidence.category || confidence.style || confidence.color || 0.7
  }
  return 0.7
}

// 获取置信度百分比
const getConfidencePercentage = (confidence) => {
  const value = getConfidenceValue(confidence)
  return Math.round(value * 100)
}

// 获取置信度颜色
const getConfidenceColor = (confidence) => {
  const value = typeof confidence === 'number' ? confidence : getConfidenceValue(confidence)
  if (value >= 0.8) return '#67c23a'
  if (value >= 0.6) return '#e6a23c'
  return '#f56c6c'
}

// 获取置信度标签类型
const getConfidenceType = (confidence) => {
  const value = typeof confidence === 'number' ? confidence : getConfidenceValue(confidence)
  if (value >= 0.8) return 'success'
  if (value >= 0.6) return 'warning'
  return 'danger'
}

// 获取材质中文名称
const getMaterialName = (material) => {
  const materialMap = {
    'wool': '羊毛',
    'cotton': '棉质',
    'silk': '丝绸',
    'leather': '皮革',
    'polyester': '聚酯纤维',
    'denim': '牛仔布',
    'linen': '亚麻',
    'cashmere': '羊绒',
    'mixed': '混合材质',  // 添加mixed的映射
    'unknown': '未知'
  }
  return materialMap[material?.toLowerCase()] || '未知'
}

// 获取颜色中文名称
const getColorName = (color) => {
  // 如果已经是中文颜色名称，直接返回
  if (color && /[\u4e00-\u9fff]/.test(color)) {
    return color
  }
  
  const colorMap = {
    'black': '纯黑色',
    'white': '纯白色',
    'brown': '深棕色',
    'red': '正红色',
    'orange': '正橙色',
    'yellow': '正黄色',
    'green': '正绿色',
    'blue': '正蓝色',
    'purple': '正紫色',
    'pink': '粉红色',
    'gray': '中灰色',
    'grey': '中灰色',
    'beige': '米色',
    'mixed': '混合色',  // 添加mixed的映射
    'unknown': '未知颜色'
  }
  return colorMap[color?.toLowerCase()] || color || '未知颜色'
}

// 获取类别中文名称
const getCategoryName = (category) => {
  const categoryMap = {
    'top': '上衣',
    'bottom': '裤子',
    'dress': '裙子',
    'outerwear': '外套',
    'shoes': '鞋子',
    'accessories': '配饰',
    'short_sleeve': '短袖'  // 添加短袖映射
  }
  return categoryMap[category?.toLowerCase()] || category || '未知'
}

// 获取服装项的文字描述（如"蓝色牛仔裤"）
const getItemDescription = (item) => {
  const parts = []
  
  // 颜色
  if (item.color) {
    const colorName = getColorName(item.color)
    if (colorName && colorName !== '未知') {
      parts.push(colorName)
    }
  }
  
  // 类别
  if (item.category) {
    const categoryName = getCategoryName(item.category)
    if (categoryName && categoryName !== '未知') {
      parts.push(categoryName)
    }
  }
  
  // 名称（如果没有颜色和类别，使用名称）
  if (parts.length === 0 && item.name) {
    parts.push(item.name)
  }
  
  return parts.join('') || '未知服装'
}
</script>

<style lang="scss" scoped>
.inspiration {
  min-height: 100vh;
  background: linear-gradient(135deg, #fff9f0 0%, #fefefe 50%, #f0f9ff 100%);
  padding: 32px;
}

.page-header {
  text-align: center;
  margin-bottom: 32px;
  
  h1 {
    font-size: 36px;
    font-weight: 700;
    background: linear-gradient(135deg, #ff9a9e 0%, #fecfef 50%, #fecfef 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin-bottom: 12px;
  }
  
  p {
    color: #8a8a8a;
    font-size: 16px;
  }
}

.page-content {
  max-width: 900px;
  margin: 0 auto;
}

// 标签页样式
:deep(.inspiration-tabs) {
  .el-tabs__header {
    margin-bottom: 24px;
  }
  
  .el-tabs__nav {
    background: rgba(255, 255, 255, 0.8);
    border-radius: 12px;
    padding: 8px;
  }
  
  .el-tabs__item {
    font-size: 16px;
    font-weight: 600;
    color: #8a8a8a;
    padding: 12px 24px;
    
    &.is-active {
      color: #ff9a9e;
      background: linear-gradient(135deg, #ff9a9e 0%, #fecfef 100%);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
      background-clip: text;
    }
  }
  
  .el-tabs__active-bar {
    background: linear-gradient(135deg, #ff9a9e 0%, #fecfef 100%);
    height: 3px;
  }
}

// ========== 风格测试样式 ==========
.quiz-container {
  min-height: 500px;
}

.quiz-intro {
  .intro-card {
    background: linear-gradient(135deg, rgba(255, 154, 158, 0.1) 0%, rgba(254, 207, 239, 0.1) 100%);
    border: 2px solid rgba(255, 154, 158, 0.2);
    border-radius: 20px;
    box-shadow: 0 8px 32px rgba(255, 154, 158, 0.15);
  }
  
  .intro-content {
    text-align: center;
    padding: 40px 20px;
    
    .intro-icon {
      font-size: 64px;
      color: #ff9a9e;
      margin-bottom: 24px;
    }
    
    h2 {
      font-size: 28px;
      font-weight: 700;
      color: #5a5a5a;
      margin-bottom: 16px;
    }
    
    p {
      font-size: 16px;
      color: #8a8a8a;
      margin-bottom: 12px;
    }
    
    .intro-hint {
      color: #ff9a9e;
      font-weight: 600;
      margin-bottom: 32px;
    }
    
    .start-btn {
      padding: 14px 40px;
      font-size: 16px;
      font-weight: 600;
      background: linear-gradient(135deg, #ff9a9e 0%, #fecfef 100%);
      border: none;
      border-radius: 25px;
      box-shadow: 0 4px 15px rgba(255, 154, 158, 0.3);
      transition: all 0.3s;
      
      &:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(255, 154, 158, 0.4);
      }
    }
  }
}

.quiz-questions {
  .question-card {
    background: rgba(255, 255, 255, 0.95);
    border-radius: 20px;
    box-shadow: 0 8px 32px rgba(255, 154, 158, 0.15);
    border: 2px solid rgba(255, 154, 158, 0.1);
  }
  
  .question-header {
    margin-bottom: 24px;
  }
  
  .question-progress {
    display: flex;
    align-items: center;
    gap: 16px;
    margin-bottom: 8px;
    
    span {
      font-size: 14px;
      color: #8a8a8a;
      font-weight: 600;
      white-space: nowrap;
    }
    
    .progress-bar {
      flex: 1;
    }
  }
  
  .question-content {
    padding: 8px 0;
  }
  
  .question-title {
    font-size: 22px;
    font-weight: 700;
    color: #5a5a5a;
    margin-bottom: 32px;
    line-height: 1.6;
  }
  
  .options-list {
    display: flex;
    flex-direction: column;
    gap: 16px;
    margin-bottom: 32px;
  }
  
  .option-item {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 20px 24px;
    background: rgba(255, 255, 255, 0.8);
    border: 2px solid rgba(255, 154, 158, 0.2);
    border-radius: 12px;
    cursor: pointer;
    transition: all 0.3s;
    
    &:hover {
      background: rgba(255, 154, 158, 0.1);
      border-color: rgba(255, 154, 158, 0.4);
      transform: translateX(4px);
    }
    
    &.selected {
      background: linear-gradient(135deg, rgba(255, 154, 158, 0.15) 0%, rgba(254, 207, 239, 0.15) 100%);
      border-color: #ff9a9e;
      box-shadow: 0 4px 12px rgba(255, 154, 158, 0.2);
    }
    
    .option-label {
      display: flex;
      align-items: center;
      gap: 12px;
      flex: 1;
    }
    
    .option-letter {
      font-size: 18px;
      font-weight: 700;
      color: #ff9a9e;
      min-width: 24px;
    }
    
    .option-text {
      font-size: 16px;
      color: #5a5a5a;
      line-height: 1.6;
    }
    
    .option-check {
      font-size: 24px;
      color: #ff9a9e;
    }
  }
  
  .question-actions {
    display: flex;
    justify-content: space-between;
    gap: 16px;
    padding-top: 24px;
    border-top: 1px solid rgba(255, 154, 158, 0.2);
    
    .nav-btn {
      padding: 12px 32px;
      font-size: 16px;
      font-weight: 600;
      border-radius: 25px;
      
      &:not(:disabled) {
        background: linear-gradient(135deg, #ff9a9e 0%, #fecfef 100%);
        border: none;
        box-shadow: 0 4px 15px rgba(255, 154, 158, 0.3);
        
        &:hover {
          transform: translateY(-2px);
          box-shadow: 0 6px 20px rgba(255, 154, 158, 0.4);
        }
      }
    }
  }
}

.quiz-result {
  .result-card {
    background: linear-gradient(135deg, rgba(255, 154, 158, 0.1) 0%, rgba(254, 207, 239, 0.1) 100%);
    border: 2px solid rgba(255, 154, 158, 0.2);
    border-radius: 20px;
    box-shadow: 0 8px 32px rgba(255, 154, 158, 0.15);
  }
  
  .result-header {
    text-align: center;
    padding: 32px 0;
    border-bottom: 2px solid rgba(255, 154, 158, 0.2);
    margin-bottom: 32px;
    
    .result-icon {
      font-size: 64px;
      color: #ff9a9e;
      margin-bottom: 16px;
    }
    
    h2 {
      font-size: 24px;
      font-weight: 600;
      color: #8a8a8a;
      margin-bottom: 16px;
    }
    
    .result-style-name {
      font-size: 36px;
      font-weight: 700;
      background: linear-gradient(135deg, #ff9a9e 0%, #fecfef 100%);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
      background-clip: text;
    }
  }
  
  .result-content {
    padding: 0 20px;
    
    .result-description {
      margin-bottom: 32px;
      
      p {
        font-size: 16px;
        line-height: 1.8;
        color: #5a5a5a;
        text-align: justify;
      }
    }
    
    .result-features {
      h4 {
        font-size: 18px;
        font-weight: 600;
        color: #5a5a5a;
        margin-bottom: 16px;
      }
      
      .features-list {
        display: flex;
        flex-wrap: wrap;
        gap: 12px;
        
        .feature-tag {
          padding: 8px 16px;
          font-size: 14px;
          background: rgba(255, 154, 158, 0.1);
          border: 1px solid rgba(255, 154, 158, 0.3);
          color: #ff9a9e;
          border-radius: 20px;
        }
      }
    }
  }
  
  .result-actions {
    display: flex;
    justify-content: center;
    gap: 16px;
    padding-top: 32px;
    margin-top: 32px;
    border-top: 2px solid rgba(255, 154, 158, 0.2);
    
    .restart-btn,
    .share-btn {
      padding: 12px 32px;
      font-size: 16px;
      font-weight: 600;
      border-radius: 25px;
    }
    
    .restart-btn {
      background: linear-gradient(135deg, #ff9a9e 0%, #fecfef 100%);
      border: none;
      box-shadow: 0 4px 15px rgba(255, 154, 158, 0.3);
      
      &:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(255, 154, 158, 0.4);
      }
    }
    
    .share-btn {
      background: rgba(255, 255, 255, 0.8);
      border: 2px solid rgba(255, 154, 158, 0.3);
      color: #ff9a9e;
      
      &:hover {
        background: rgba(255, 154, 158, 0.1);
        border-color: #ff9a9e;
      }
    }
  }
}

// ========== 图片分析样式 ==========
.analysis-container {
  .upload-card {
    background: rgba(255, 255, 255, 0.95);
    border-radius: 20px;
    box-shadow: 0 8px 32px rgba(255, 154, 158, 0.15);
    border: 2px solid rgba(255, 154, 158, 0.1);
    margin-bottom: 24px;
  }
  
  .card-header {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 18px;
    font-weight: 600;
    color: #5a5a5a;
    
    i {
      color: #ff9a9e;
    }
  }
  
  .upload-area {
    padding: 20px;
  }
  
  .upload-dragger {
    width: 100%;
  }
  
  .upload-placeholder {
    padding: 60px 20px;
    text-align: center;
    
    .upload-icon {
      font-size: 64px;
      color: #ff9a9e;
      margin-bottom: 24px;
    }
    
    .upload-text {
      p {
        font-size: 16px;
        color: #5a5a5a;
        margin-bottom: 8px;
      }
      
      .upload-hint {
        font-size: 14px;
        color: #8a8a8a;
      }
    }
  }
  
  .uploaded-image {
    position: relative;
    max-width: 100%;
    max-height: 500px;
    margin: 0 auto;
    border-radius: 12px;
    overflow: hidden;
    
    img {
      width: 100%;
      height: auto;
      display: block;
    }
    
    .image-overlay {
      position: absolute;
      top: 0;
      left: 0;
      right: 0;
      bottom: 0;
      background: rgba(0, 0, 0, 0.5);
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 16px;
      opacity: 0;
      transition: opacity 0.3s;
    }
    
    &:hover .image-overlay {
      opacity: 1;
    }
  }
  
  .analysis-result {
    margin-bottom: 24px;
    
    .analysis-content {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
      gap: 24px;
      padding: 20px;
    }
    
    .analysis-item {
      h4 {
        font-size: 14px;
        color: #8a8a8a;
        margin-bottom: 8px;
      }
      
      .category-edit-container {
        display: flex;
        align-items: center;
        gap: 8px;
        flex-wrap: wrap;
        
        .edit-category-btn {
          color: #ff9a9e;
          font-size: 12px;
          padding: 4px 8px;
          
          &:hover {
            background-color: rgba(255, 154, 158, 0.1);
          }
        }
        
        .edit-actions {
          display: flex;
          gap: 8px;
        }
      }
      
      .color-info {
        display: flex;
        align-items: center;
        gap: 8px;
        
        .color-preview {
          width: 24px;
          height: 24px;
          border-radius: 50%;
          border: 2px solid rgba(255, 154, 158, 0.3);
        }
      }
    }
  }
  
  .recommendations {
    margin-top: 32px;
    
    h3 {
      font-size: 24px;
      font-weight: 700;
      color: #5a5a5a;
      margin-bottom: 24px;
    }
    
    .recommendations-grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
      gap: 24px;
    }
    
    .outfit-card {
      background: rgba(255, 255, 255, 0.95);
      border-radius: 16px;
      padding: 20px;
      box-shadow: 0 4px 16px rgba(255, 154, 158, 0.1);
      border: 2px solid rgba(255, 154, 158, 0.1);
      
      .outfit-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 16px;
        
        h4 {
          font-size: 18px;
          font-weight: 600;
          color: #5a5a5a;
        }
        
        .header-right {
          display: flex;
          align-items: center;
          gap: 12px;
          
          .refresh-btn,
          .refresh-all-btn {
            color: #ff9a9e;
            font-size: 14px;
            padding: 4px 12px;
            transition: all 0.3s;
            
            &:hover {
              color: #ff6b9d;
              background-color: rgba(255, 154, 158, 0.1);
            }
            
            i {
              transition: transform 0.3s;
            }
            
            &.is-loading i,
            &:hover i {
              animation: spin 1s linear infinite;
            }
          }
          
          .refresh-all-btn {
            color: #67c23a;
            
            &:hover {
              color: #529b2e;
              background-color: rgba(103, 194, 58, 0.1);
            }
          }
        }
      }
      
      .outfit-reason {
        margin-bottom: 16px;
        padding: 12px;
        background: rgba(255, 154, 158, 0.05);
        border-radius: 8px;
        
        h5 {
          font-size: 14px;
          font-weight: 600;
          color: #ff9a9e;
          margin-bottom: 8px;
        }
        
        p {
          font-size: 14px;
          color: #8a8a8a;
          line-height: 1.6;
        }
      }
      
      .outfit-actions {
        display: flex;
        gap: 12px;
      }
    }
  }
  
  .empty-state,
  .loading-state {
    text-align: center;
    padding: 60px 20px;
    
    .loading-content {
      .loading-icon {
        font-size: 48px;
        color: #ff9a9e;
        margin-bottom: 16px;
      }
      
      p {
        font-size: 16px;
        color: #5a5a5a;
        margin-bottom: 8px;
      }
      
      .loading-hint {
        font-size: 14px;
        color: #8a8a8a;
      }
    }
  }
}

// ========== 时尚顾问样式 ==========
.advisor-container {
  padding: 20px 0;
  
  .advisor-card {
    background: linear-gradient(135deg, #fff5f5 0%, #ffe8e8 50%, #fff0f5 100%);
    border: none;
    box-shadow: 0 8px 24px rgba(255, 182, 193, 0.15);
    border-radius: 16px;
    overflow: hidden;
    
    .card-header {
      display: flex;
      align-items: center;
      gap: 12px;
      font-size: 18px;
      font-weight: 600;
      color: #d63384;
      
      i {
        font-size: 20px;
      }
    }
    
    .advisor-content {
      width: 100%;
      height: 700px;
      border-radius: 12px;
      overflow: hidden;
      background: #fff;
      
      .advisor-iframe {
        width: 100%;
        height: 100%;
        border: none;
        border-radius: 12px;
      }
    }
  }
}

// 响应式设计
@media (max-width: 768px) {
  .inspiration {
    padding: 16px;
  }
  
  .page-header h1 {
    font-size: 28px;
  }
  
  .quiz-questions .question-title {
    font-size: 18px;
  }
  
  .option-item {
    padding: 16px;
  }
  
  .result-style-name {
    font-size: 28px;
  }
  
  .advisor-container {
    .advisor-card {
      .advisor-content {
        height: 500px;
        min-height: 500px;
      }
    }
  }
}

// 旋转动画
@keyframes spin {
  from {
    transform: rotate(0deg);
  }
  to {
    transform: rotate(360deg);
  }
}
</style>

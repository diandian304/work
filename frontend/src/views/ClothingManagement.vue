<template>
  <div class="clothing-management">
    <!-- 页面头部 -->
    <div class="page-header">
      <div class="header-content">
        <h1>
          <i class="fas fa-tshirt mr-3"></i>
          衣柜管理
        </h1>
        <p>管理您的服装收藏，添加标签和分类</p>
      </div>
      <div class="header-actions">
        <el-button type="primary" @click="showUploadDialog = true" :icon="Plus" size="large">
          上传图片
        </el-button>
        <el-button type="success" @click="showCreateOutfitDialog = true" :icon="Collection" size="large">
          创建组合
        </el-button>
      </div>
    </div>

    <!-- 筛选和搜索 -->
    <div class="filters-section">
      <div class="filters-row">
        <el-input
          v-model="searchQuery"
          placeholder="搜索名称、备注..."
          :prefix-icon="Search"
          clearable
          @input="handleSearch"
          class="search-input"
          size="large"
        />
        
        <el-select
          v-model="filters.season"
          placeholder="所有季节"
          clearable
          @change="handleFilterChange"
          class="filter-select"
          size="large"
        >
          <el-option
            v-for="season in seasonOptions"
            :key="season"
            :label="season"
            :value="season"
          />
        </el-select>
        
        <el-select
          v-model="filters.clothing_type"
          placeholder="所有类型"
          clearable
          @change="handleFilterChange"
          class="filter-select"
          size="large"
        >
          <el-option
            v-for="type in clothingTypeOptions"
            :key="type"
            :label="type"
            :value="type"
          />
        </el-select>
        
        <el-button @click="clearFilters" :icon="Refresh" size="large">清除筛选</el-button>
      </div>
    </div>

    <!-- 服装网格 -->
    <div class="clothing-grid" v-loading="loading">
      <div
        v-for="item in filteredItems"
        :key="item.id"
        class="clothing-card"
      >
        <div class="card-image">
          <img :src="item.image_url" :alt="item.name" @error="handleImageError" />
          <div class="card-overlay">
            <el-button
              type="primary"
              :icon="View"
              circle
              @click="viewItem(item)"
              size="large"
            />
            <el-button
              type="danger"
              :icon="Delete"
              circle
              @click="deleteItem(item)"
              size="large"
            />
            <el-button
              type="warning"
              :icon="Edit"
              circle
              @click="editItem(item)"
              size="large"
            />
          </div>
        </div>
        
        <div class="card-content">
          <h3 class="item-name">{{ item.name }}</h3>
          <p class="item-description">{{ item.description || '暂无描述' }}</p>
          <div class="item-tags">
            <el-tag
              v-for="tag in getDisplayTags(item.tags)"
              :key="tag.id"
              :type="getTagType(tag.tag_type)"
              size="small"
              class="tag-badge"
            >
              <i :class="getTagIcon(tag.tag_type)" class="mr-1"></i>
              {{ tag.tag_value }}
            </el-tag>
          </div>
        </div>
      </div>
    </div>

    <!-- 空状态 -->
    <el-empty
      v-if="!loading && filteredItems.length === 0"
      description="暂无服装，点击上传按钮添加您的第一件服装"
    >
      <el-button type="primary" @click="showUploadDialog = true" size="large">
        上传服装
      </el-button>
    </el-empty>

    <!-- 上传对话框 -->
    <el-dialog
      v-model="showUploadDialog"
      title="上传服装"
      width="600px"
      :close-on-click-modal="false"
    >
      <el-form
        ref="uploadFormRef"
        :model="uploadForm"
        :rules="uploadRules"
        label-width="100px"
      >
        <el-form-item label="服装图片" prop="file" required>
          <el-upload
            ref="uploadRef"
            :auto-upload="false"
            :on-change="handleFileChange"
            :show-file-list="false"
            accept="image/*"
            class="upload-dragger"
          >
            <div v-if="!uploadForm.file" class="upload-placeholder">
              <el-icon size="48" color="#a8e6cf">
                <Upload />
              </el-icon>
              <p>点击或拖拽上传图片</p>
            </div>
            <div v-else class="upload-preview">
              <img :src="uploadForm.previewUrl" alt="预览" />
              <el-button
                type="danger"
                size="small"
                @click="removeFile"
                :icon="Delete"
              >
                移除
              </el-button>
            </div>
          </el-upload>
        </el-form-item>

        <el-form-item label="服装名称" prop="name" required>
          <el-input v-model="uploadForm.name" placeholder="请输入服装名称" />
        </el-form-item>

        <el-form-item label="备注">
          <el-input
            v-model="uploadForm.description"
            type="textarea"
            placeholder="请输入备注信息（自由文本）"
            :rows="3"
          />
        </el-form-item>

        <el-form-item label="季节">
          <el-select v-model="uploadForm.season" placeholder="选择季节" clearable>
            <el-option
              v-for="season in seasonOptions"
              :key="season"
              :label="season"
              :value="season"
            />
          </el-select>
        </el-form-item>

        <el-form-item label="类型">
          <el-select v-model="uploadForm.clothing_type" placeholder="选择类型" clearable>
            <el-option
              v-for="type in clothingTypeOptions"
              :key="type"
              :label="type"
              :value="type"
            />
          </el-select>
        </el-form-item>
      </el-form>

      <template #footer>
        <div class="dialog-footer">
          <el-button @click="showUploadDialog = false" :disabled="uploading">取消</el-button>
          <el-button
            type="primary"
            :loading="uploading"
            @click="handleUpload"
          >
            {{ uploading ? `上传中 ${uploadProgress}%` : '上传' }}
          </el-button>
        </div>
        <!-- 上传进度条 -->
        <div v-if="uploading && uploadProgress > 0" class="upload-progress">
          <el-progress :percentage="uploadProgress" :status="uploadProgress === 100 ? 'success' : 'active'" />
        </div>
      </template>
    </el-dialog>

    <!-- 编辑对话框 -->
    <el-dialog
      v-model="showEditDialog"
      title="编辑服装信息"
      width="600px"
      :close-on-click-modal="false"
    >
      <el-form
        ref="editFormRef"
        :model="editForm"
        label-width="100px"
      >
        <el-form-item label="服装名称">
          <el-input v-model="editForm.name" />
        </el-form-item>

        <el-form-item label="备注">
          <el-input
            v-model="editForm.description"
            type="textarea"
            :rows="3"
          />
        </el-form-item>

        <el-form-item label="季节">
          <el-select v-model="editForm.season" placeholder="选择季节" clearable>
            <el-option
              v-for="season in seasonOptions"
              :key="season"
              :label="season"
              :value="season"
            />
          </el-select>
        </el-form-item>

        <el-form-item label="类型">
          <el-select v-model="editForm.clothing_type" placeholder="选择类型" clearable>
            <el-option
              v-for="type in clothingTypeOptions"
              :key="type"
              :label="type"
              :value="type"
            />
          </el-select>
        </el-form-item>
      </el-form>

      <template #footer>
        <div class="dialog-footer">
          <el-button @click="showEditDialog = false">取消</el-button>
          <el-button
            type="primary"
            :loading="updating"
            @click="handleUpdate"
          >
            保存
          </el-button>
        </div>
      </template>
    </el-dialog>

    <!-- 详情对话框 -->
    <el-dialog
      v-model="showDetailDialog"
      title="服装详情"
      width="500px"
    >
      <div v-if="selectedItem" class="item-detail">
        <div class="detail-image">
          <img :src="selectedItem.image_url" :alt="selectedItem.name" />
        </div>
        <div class="detail-content">
          <h3>{{ selectedItem.name }}</h3>
          <p><strong>备注:</strong> {{ selectedItem.description || '暂无' }}</p>
          <p><strong>分类:</strong> {{ selectedItem.category || '未设置' }}</p>
          <p><strong>颜色:</strong> {{ selectedItem.color || '未设置' }}</p>
          <p><strong>品牌:</strong> {{ selectedItem.brand || '未设置' }}</p>
          <div class="detail-tags">
            <h4>标签:</h4>
            <el-tag
              v-for="tag in selectedItem.tags"
              :key="tag.id"
              :type="getTagType(tag.tag_type)"
              class="tag-item"
            >
              {{ tag.tag_value }}
            </el-tag>
          </div>
        </div>
      </div>
    </el-dialog>

    <!-- 创建组合对话框 -->
    <el-dialog
      v-model="showCreateOutfitDialog"
      title="创建组合"
      width="700px"
      :close-on-click-modal="false"
    >
      <el-form
        ref="outfitFormRef"
        :model="outfitForm"
        :rules="outfitRules"
        label-width="100px"
      >
        <el-form-item label="组合名称" prop="name" required>
          <el-input v-model="outfitForm.name" placeholder="请输入组合名称" />
        </el-form-item>

        <el-form-item label="组合描述">
          <el-input
            v-model="outfitForm.description"
            type="textarea"
            placeholder="请输入组合描述"
            :rows="3"
          />
        </el-form-item>

        <el-form-item label="选择服装">
          <div class="outfit-item-selector">
            <div
              v-for="item in clothingItems"
              :key="item.id"
              class="outfit-select-item"
              :class="{ 'selected': outfitForm.selectedItems.includes(item.id) }"
              @click="toggleOutfitItem(item.id)"
            >
              <img :src="item.image_url" :alt="item.name" />
              <div class="select-overlay">
                <i class="fas fa-check-circle"></i>
              </div>
              <p>{{ item.name }}</p>
            </div>
          </div>
        </el-form-item>
      </el-form>

      <template #footer>
        <div class="dialog-footer">
          <el-button @click="showCreateOutfitDialog = false">取消</el-button>
          <el-button
            type="primary"
            :loading="creatingOutfit"
            @click="handleCreateOutfit"
          >
            创建
          </el-button>
        </div>
      </template>
    </el-dialog>

    <!-- 组合列表 -->
    <div class="outfits-section" v-if="outfits.length > 0">
      <div class="section-header">
        <h2>
          <i class="fas fa-layer-group mr-2"></i>
          我的组合
        </h2>
      </div>
      <div class="outfits-grid">
        <div
          v-for="outfit in outfits"
          :key="outfit.id"
          class="outfit-card"
        >
          <div class="outfit-header">
            <h3>{{ outfit.name }}</h3>
            <div class="outfit-actions">
              <el-button
                type="danger"
                :icon="Delete"
                circle
                size="small"
                @click="deleteOutfit(outfit)"
              />
            </div>
          </div>
          <p class="outfit-description">{{ outfit.description || '暂无描述' }}</p>
          <div class="outfit-items">
            <div
              v-for="item in getOutfitItems(outfit.id)"
              :key="item.id"
              class="outfit-item-thumb"
            >
              <img :src="item.image_url" :alt="item.name" />
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  Plus, Search, Refresh, View, Delete, Edit, Upload, Collection
} from '@element-plus/icons-vue'
import { clothingApi } from '@/api/clothing'

// 响应式数据
const loading = ref(false)
const uploading = ref(false)
const uploadProgress = ref(0)
const updating = ref(false)
const creatingOutfit = ref(false)
const showUploadDialog = ref(false)
const showEditDialog = ref(false)
const showDetailDialog = ref(false)
const showCreateOutfitDialog = ref(false)
const selectedItem = ref(null)
const searchQuery = ref('')
const clothingItems = ref([])
const outfits = ref([])
const outfitItemsMap = ref({})

// 筛选条件
const filters = reactive({
  season: '',
  clothing_type: ''
})

// 选项数据
const seasonOptions = ref(['春季', '夏季', '秋季', '冬季'])
const clothingTypeOptions = ref(['外套', '裙子', '上衣', '裤子', '鞋子', '配饰'])

// 上传表单
const uploadForm = reactive({
  file: null,
  previewUrl: '',
  name: '',
  description: '',
  season: '',
  clothing_type: ''
})

// 编辑表单
const editForm = reactive({
  id: null,
  name: '',
  description: '',
  season: '',
  clothing_type: ''
})

// 组合表单
const outfitForm = reactive({
  name: '',
  description: '',
  selectedItems: []
})

// 表单验证规则
const uploadRules = {
  name: [
    { required: true, message: '请输入服装名称', trigger: 'blur' }
  ]
}

const outfitRules = {
  name: [
    { required: true, message: '请输入组合名称', trigger: 'blur' }
  ]
}

// 计算属性
const filteredItems = computed(() => {
  let items = clothingItems.value

  // 搜索筛选
  if (searchQuery.value) {
    const query = searchQuery.value.toLowerCase()
    items = items.filter(item =>
      item.name?.toLowerCase().includes(query) ||
      item.description?.toLowerCase().includes(query)
    )
  }

  // 季节筛选
  if (filters.season) {
    items = items.filter(item =>
      item.tags?.some(tag => tag.tag_type === 'season' && tag.tag_value === filters.season)
    )
  }

  // 类型筛选
  if (filters.clothing_type) {
    items = items.filter(item =>
      item.tags?.some(tag => tag.tag_type === 'type' && tag.tag_value === filters.clothing_type)
    )
  }

  return items
})

  // 方法
  const loadClothingItems = async () => {
    loading.value = true
    try {
      const response = await clothingApi.getClothingList({
        skip: 0,
        limit: 500  // 调整为500，符合后端限制
      })
      clothingItems.value = response.data || []
    } catch (error) {
      console.error('加载服装列表失败:', error)
      ElMessage.error('加载服装列表失败')
    } finally {
      loading.value = false
    }
  }

const loadOutfits = async () => {
  try {
    const response = await clothingApi.getOutfits()
    outfits.value = response.data || []
    
    // 加载每个组合的详情
    for (const outfit of outfits.value) {
      try {
        const detailResponse = await clothingApi.getOutfit(outfit.id)
        outfitItemsMap.value[outfit.id] = detailResponse.data.items || []
      } catch (error) {
        console.error(`加载组合 ${outfit.id} 详情失败:`, error)
        outfitItemsMap.value[outfit.id] = []
      }
    }
  } catch (error) {
    console.error('加载组合列表失败:', error)
  }
}

const loadOptions = async () => {
  try {
    const response = await clothingApi.getTagOptions()
    if (response.data) {
      seasonOptions.value = response.data.seasons || seasonOptions.value
      clothingTypeOptions.value = response.data.clothing_types || clothingTypeOptions.value
    }
  } catch (error) {
    console.error('加载选项失败:', error)
  }
}

const handleFileChange = (file) => {
  uploadForm.file = file.raw
  uploadForm.previewUrl = URL.createObjectURL(file.raw)
}

const removeFile = () => {
  uploadForm.file = null
  uploadForm.previewUrl = ''
}

const handleUpload = async () => {
  if (!uploadForm.file) {
    ElMessage.warning('请选择要上传的图片')
    return
  }
  
  uploading.value = true
  uploadProgress.value = 0
  
  try {
    const formData = new FormData()
    formData.append('file', uploadForm.file)
    formData.append('name', uploadForm.name)
    formData.append('description', uploadForm.description || '')
    if (uploadForm.season) {
      formData.append('season', uploadForm.season)
    }
    if (uploadForm.clothing_type) {
      formData.append('clothing_type', uploadForm.clothing_type)
    }
    
    // 添加上传进度回调
    await clothingApi.uploadClothing(formData, (progress) => {
      uploadProgress.value = progress
    })
    
    // 重置表单
    Object.assign(uploadForm, {
      file: null,
      previewUrl: '',
      name: '',
      description: '',
      season: '',
      clothing_type: ''
    })
    uploadProgress.value = 0
    showUploadDialog.value = false
    
    // 重新加载列表
    await loadClothingItems()
    ElMessage.success('上传成功')
  } catch (error) {
    console.error('上传失败:', error)
    uploadProgress.value = 0
    ElMessage.error('上传失败: ' + (error.response?.data?.detail || error.message))
  } finally {
    uploading.value = false
  }
}

const editItem = (item) => {
  selectedItem.value = item
  editForm.id = item.id
  editForm.name = item.name || ''
  editForm.description = item.description || ''
  
  // 从标签中获取季节和类型
  const seasonTag = item.tags?.find(tag => tag.tag_type === 'season')
  const typeTag = item.tags?.find(tag => tag.tag_type === 'type')
  editForm.season = seasonTag?.tag_value || ''
  editForm.clothing_type = typeTag?.tag_value || ''
  
  showEditDialog.value = true
}

const handleUpdate = async () => {
  updating.value = true
  try {
    await clothingApi.updateClothing(editForm.id, {
      name: editForm.name,
      description: editForm.description,
      season: editForm.season || null,
      clothing_type: editForm.clothing_type || null
    })
    
    showEditDialog.value = false
    await loadClothingItems()
    ElMessage.success('更新成功')
  } catch (error) {
    console.error('更新失败:', error)
    ElMessage.error('更新失败: ' + (error.response?.data?.detail || error.message))
  } finally {
    updating.value = false
  }
}

const viewItem = (item) => {
  selectedItem.value = item
  showDetailDialog.value = true
}

const deleteItem = async (item) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除"${item.name}"吗？`,
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    await clothingApi.deleteClothing(item.id)
    await loadClothingItems()
    ElMessage.success('删除成功')
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除失败:', error)
      ElMessage.error('删除失败: ' + (error.response?.data?.detail || error.message))
    }
  }
}

const handleSearch = () => {
  // 搜索由computed自动处理
}

const handleFilterChange = () => {
  // 筛选由computed自动处理
}

const clearFilters = () => {
  searchQuery.value = ''
  filters.season = ''
  filters.clothing_type = ''
}

const getTagType = (tagType) => {
  const typeMap = {
    'season': 'success',
    'type': 'primary',
    'category': 'info',
    'color': 'warning',
    'style': 'danger'
  }
  return typeMap[tagType] || 'default'
}

const getTagIcon = (tagType) => {
  const iconMap = {
    'season': 'fas fa-leaf',
    'type': 'fas fa-tag',
    'category': 'fas fa-th-large',
    'color': 'fas fa-palette',
    'style': 'fas fa-star'
  }
  return iconMap[tagType] || 'fas fa-tag'
}

const getDisplayTags = (tags) => {
  if (!tags) return []
  // 只显示季节和类型标签
  return tags.filter(tag => tag.tag_type === 'season' || tag.tag_type === 'type')
}

const handleImageError = (event) => {
  event.target.src = 'https://via.placeholder.com/300x300?text=Image+Not+Found'
}

const toggleOutfitItem = (itemId) => {
  const index = outfitForm.selectedItems.indexOf(itemId)
  if (index > -1) {
    outfitForm.selectedItems.splice(index, 1)
  } else {
    outfitForm.selectedItems.push(itemId)
  }
}

const handleCreateOutfit = async () => {
  if (!outfitForm.name) {
    ElMessage.warning('请输入组合名称')
    return
  }
  
  if (outfitForm.selectedItems.length === 0) {
    ElMessage.warning('请至少选择一件服装')
    return
  }
  
  creatingOutfit.value = true
  try {
    const formData = new FormData()
    formData.append('name', outfitForm.name)
    formData.append('description', outfitForm.description || '')
    formData.append('clothing_item_ids', outfitForm.selectedItems.join(','))
    
    await clothingApi.createOutfit(formData)
    
    // 重置表单
    outfitForm.name = ''
    outfitForm.description = ''
    outfitForm.selectedItems = []
    showCreateOutfitDialog.value = false
    
    // 重新加载组合列表
    await loadOutfits()
    ElMessage.success('组合创建成功')
  } catch (error) {
    console.error('创建组合失败:', error)
    ElMessage.error('创建组合失败: ' + (error.response?.data?.detail || error.message))
  } finally {
    creatingOutfit.value = false
  }
}

const deleteOutfit = async (outfit) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除组合"${outfit.name}"吗？`,
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    await clothingApi.deleteOutfit(outfit.id)
    await loadOutfits()
    ElMessage.success('删除成功')
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除组合失败:', error)
      ElMessage.error('删除组合失败: ' + (error.response?.data?.detail || error.message))
    }
  }
}

const getOutfitItems = (outfitId) => {
  return outfitItemsMap.value[outfitId] || []
}

// 生命周期
onMounted(async () => {
  await loadOptions()
  await loadClothingItems()
  await loadOutfits()
})
</script>

<style lang="scss" scoped>
.clothing-management {
  min-height: 100vh;
  background: linear-gradient(135deg, #fff9f0 0%, #fefefe 100%);
  padding: 32px;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 32px;
  padding: 32px;
  background: linear-gradient(135deg, #ffd1dc 0%, #a8e6cf 100%);
  border-radius: 24px;
  box-shadow: 0 8px 32px rgba(168, 230, 207, 0.3);
  border: 2px solid transparent;
  transition: all 0.3s ease;
  
  &:hover {
    border-color: rgba(168, 230, 207, 0.5);
  }
  
  .header-content {
    h1 {
      font-size: 40px;
      font-weight: 700;
      color: #ffffff;
      margin-bottom: 12px;
      display: flex;
      align-items: center;
      
      i {
        color: #ffffff;
        margin-right: 12px;
        font-size: 40px;
      }
    }
    
    p {
      color: #ffffff;
      font-size: 18px;
      font-weight: 500;
      opacity: 0.95;
    }
  }
  
  .header-actions {
    display: flex;
    gap: 16px;
    
    .el-button {
      height: 48px;
      font-size: 18px;
      font-weight: 600;
      border-radius: 12px;
      box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
      
      &.el-button--primary {
        background: linear-gradient(135deg, #ffffff 0%, #fff9f0 100%);
        color: #a8e6cf;
        border: 2px solid #ffffff;
        
        &:hover {
          background: linear-gradient(135deg, #fff9f0 0%, #ffffff 100%);
          transform: translateY(-2px);
          box-shadow: 0 6px 16px rgba(0, 0, 0, 0.2);
        }
      }
      
      &.el-button--success {
        background: linear-gradient(135deg, #ffffff 0%, #fff9f0 100%);
        color: #ffb3c6;
        border: 2px solid #ffffff;
        
        &:hover {
          background: linear-gradient(135deg, #fff9f0 0%, #ffffff 100%);
          transform: translateY(-2px);
          box-shadow: 0 6px 16px rgba(0, 0, 0, 0.2);
        }
      }
    }
  }
}

.filters-section {
  background: linear-gradient(135deg, #ffffff 0%, #fff9f0 100%);
  padding: 28px;
  border-radius: 24px;
  box-shadow: 0 8px 32px rgba(168, 230, 207, 0.2);
  margin-bottom: 32px;
  border: 2px solid rgba(168, 230, 207, 0.3);
}

.filters-row {
  display: flex;
  gap: 12px;
  align-items: center;
  flex-wrap: wrap;
}

.search-input {
  flex: 1;
  min-width: 250px;
}

.filter-select {
  min-width: 150px;
}

.clothing-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 28px;
  margin-bottom: 56px;
}

.clothing-card {
  background: linear-gradient(135deg, #ffffff 0%, #fff9f0 100%);
  border-radius: 20px;
  box-shadow: 0 8px 32px rgba(168, 230, 207, 0.2);
  overflow: hidden;
  transition: all 0.3s ease;
  cursor: pointer;
  border: 2px solid rgba(168, 230, 207, 0.2);
  
  &:hover {
    transform: translateY(-6px);
    box-shadow: 0 12px 40px rgba(168, 230, 207, 0.35);
    border-color: #a8e6cf;
    
    .card-overlay {
      opacity: 1;
    }
    
    .card-image img {
      transform: scale(1.05);
    }
  }
}

.card-image {
  position: relative;
  width: 100%;
  height: 320px;
  overflow: hidden;
  background: linear-gradient(135deg, #ffd1dc 0%, #a8e6cf 100%);
  
  img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    transition: transform 0.3s ease;
  }
  
  .card-overlay {
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: rgba(168, 230, 207, 0.85);
    backdrop-filter: blur(4px);
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 16px;
    opacity: 0;
    transition: opacity 0.3s ease;
    
    .el-button {
      box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
      
      &.el-button--primary {
        background: linear-gradient(135deg, #ffffff 0%, #fff9f0 100%);
        color: #a8e6cf;
        border: 2px solid #ffffff;
      }
      
      &.el-button--danger {
        background: linear-gradient(135deg, #ffb3c6 0%, #ff9bb8 100%);
        border: none;
      }
      
      &.el-button--warning {
        background: linear-gradient(135deg, #fff4b3 0%, #ffe8a3 100%);
        border: none;
        color: #8a6a3d;
      }
    }
  }
}

.card-content {
  padding: 20px;
  background: linear-gradient(135deg, #ffffff 0%, #fff9f0 100%);
  
  .item-name {
    font-size: 20px;
    font-weight: 700;
    color: #5a5a5a;
    margin-bottom: 10px;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }
  
  .item-description {
    color: #8a8a8a;
    font-size: 16px;
    margin-bottom: 16px;
    overflow: hidden;
    text-overflow: ellipsis;
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
    line-height: 1.6;
  }
  
  .item-tags {
    display: flex;
    gap: 10px;
    flex-wrap: wrap;
    
    .el-tag {
      font-size: 14px;
      padding: 6px 12px;
      border-radius: 12px;
      font-weight: 500;
      
      &.el-tag--success {
        background: linear-gradient(135deg, #a8e6cf 0%, #92d4bd 100%);
        color: #ffffff;
        border: none;
      }
      
      &.el-tag--primary {
        background: linear-gradient(135deg, #ffb3c6 0%, #ff9bb8 100%);
        color: #ffffff;
        border: none;
      }
    }
  }
}

.tag-badge {
  i {
    font-size: 12px;
  }
}

.upload-dragger {
  width: 100%;
  
  .upload-placeholder {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    height: 180px;
    border: 3px dashed #a8e6cf;
    border-radius: 16px;
    background: linear-gradient(135deg, #fff9f0 0%, #ffffff 100%);
    cursor: pointer;
    transition: all 0.3s ease;
    
    &:hover {
      border-color: #ffd1dc;
      background: linear-gradient(135deg, #ffffff 0%, #fff9f0 100%);
      transform: scale(1.02);
      box-shadow: 0 4px 16px rgba(168, 230, 207, 0.3);
    }
    
    p {
      margin-top: 16px;
      color: #8a8a8a;
      font-size: 16px;
      font-weight: 500;
    }
    
    .el-icon {
      color: #a8e6cf;
    }
  }
  
  .upload-preview {
    position: relative;
    
    img {
      width: 100%;
      height: 150px;
      object-fit: cover;
      border-radius: 8px;
    }
    
    .el-button {
      position: absolute;
      top: 8px;
      right: 8px;
    }
  }
}

.upload-progress {
  margin-top: 16px;
  padding: 0 20px 20px;
}

.item-detail {
  .detail-image {
    text-align: center;
    margin-bottom: 28px;
    
    img {
      max-width: 100%;
      max-height: 450px;
      border-radius: 16px;
      box-shadow: 0 8px 24px rgba(168, 230, 207, 0.2);
      border: 2px solid rgba(168, 230, 207, 0.3);
    }
  }
  
  .detail-content {
    h3 {
      color: #5a5a5a;
      margin-bottom: 20px;
      font-size: 24px;
      font-weight: 700;
    }
    
    p {
      margin-bottom: 16px;
      color: #5a5a5a;
      font-size: 16px;
      line-height: 1.6;
    }
    
    .detail-tags {
      margin-top: 28px;
      
      h4 {
        color: #5a5a5a;
        margin-bottom: 16px;
        font-size: 18px;
        font-weight: 600;
      }
      
      .tag-item {
        margin-right: 10px;
        margin-bottom: 10px;
        font-size: 14px;
        padding: 8px 14px;
        border-radius: 12px;
      }
    }
  }
}

.outfit-item-selector {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(110px, 1fr));
  gap: 16px;
  max-height: 400px;
  overflow-y: auto;
  padding: 16px;
  background: linear-gradient(135deg, #fff9f0 0%, #ffffff 100%);
  border-radius: 16px;
  border: 2px solid rgba(168, 230, 207, 0.3);
  
  &::-webkit-scrollbar {
    width: 8px;
  }
  
  &::-webkit-scrollbar-track {
    background: #f0f0f0;
    border-radius: 4px;
  }
  
  &::-webkit-scrollbar-thumb {
    background: linear-gradient(135deg, #a8e6cf 0%, #ffd1dc 100%);
    border-radius: 4px;
    
    &:hover {
      background: linear-gradient(135deg, #92d4bd 0%, #ffb3c6 100%);
    }
  }
}

.outfit-select-item {
  position: relative;
  cursor: pointer;
  border-radius: 12px;
  overflow: hidden;
  transition: all 0.3s ease;
  border: 2px solid transparent;
  
  img {
    width: 100%;
    height: 110px;
    object-fit: cover;
  }
  
  p {
    padding: 10px;
    font-size: 14px;
    font-weight: 500;
    color: #5a5a5a;
    text-align: center;
    background: linear-gradient(135deg, #ffffff 0%, #fff9f0 100%);
    margin: 0;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }
  
  .select-overlay {
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: rgba(168, 230, 207, 0.85);
    backdrop-filter: blur(4px);
    display: flex;
    align-items: center;
    justify-content: center;
    opacity: 0;
    transition: opacity 0.3s ease;
    
    i {
      font-size: 36px;
      color: #ffffff;
    }
  }
  
  &.selected {
    border: 3px solid #a8e6cf;
    box-shadow: 0 4px 16px rgba(168, 230, 207, 0.4);
    
    .select-overlay {
      opacity: 1;
      background: rgba(255, 209, 220, 0.9);
    }
  }
  
  &:hover {
    transform: scale(1.08);
    border-color: #ffd1dc;
    box-shadow: 0 4px 16px rgba(168, 230, 207, 0.3);
  }
}

.outfits-section {
  margin-top: 56px;
  
  .section-header {
    margin-bottom: 32px;
    padding: 24px;
    background: linear-gradient(135deg, #ffd1dc 0%, #a8e6cf 100%);
    border-radius: 20px;
    box-shadow: 0 8px 24px rgba(168, 230, 207, 0.3);
    
    h2 {
      font-size: 28px;
      font-weight: 700;
      color: #ffffff;
      display: flex;
      align-items: center;
      
      i {
        color: #ffffff;
        margin-right: 12px;
        font-size: 28px;
      }
    }
  }
}

.outfits-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
  gap: 28px;
}

.outfit-card {
  background: linear-gradient(135deg, #ffffff 0%, #fff9f0 100%);
  border-radius: 20px;
  padding: 24px;
  box-shadow: 0 8px 32px rgba(168, 230, 207, 0.2);
  transition: all 0.3s ease;
  border: 2px solid rgba(168, 230, 207, 0.2);
  
  &:hover {
    transform: translateY(-6px);
    box-shadow: 0 12px 40px rgba(168, 230, 207, 0.35);
    border-color: #a8e6cf;
  }
}

.outfit-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
  
  h3 {
    font-size: 22px;
    font-weight: 700;
    color: #5a5a5a;
  }
  
  .el-button {
    &.el-button--danger {
      background: linear-gradient(135deg, #ffb3c6 0%, #ff9bb8 100%);
      border: none;
      
      &:hover {
        background: linear-gradient(135deg, #ff9bb8 0%, #ff83a3 100%);
      }
    }
  }
}

.outfit-description {
  color: #8a8a8a;
  font-size: 16px;
  margin-bottom: 20px;
  line-height: 1.6;
}

.outfit-items {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.outfit-item-thumb {
  width: 72px;
  height: 72px;
  border-radius: 12px;
  overflow: hidden;
  border: 2px solid rgba(168, 230, 207, 0.3);
  transition: all 0.3s ease;
  
  &:hover {
    border-color: #a8e6cf;
    transform: scale(1.1);
    box-shadow: 0 4px 12px rgba(168, 230, 207, 0.3);
  }
  
  img {
    width: 100%;
    height: 100%;
    object-fit: cover;
  }
}

@media (max-width: 768px) {
  .page-header {
    flex-direction: column;
    gap: 16px;
    text-align: center;
  }
  
  .filters-row {
    flex-direction: column;
    align-items: stretch;
  }
  
  .clothing-grid {
    grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
  }
  
  .outfits-grid {
    grid-template-columns: 1fr;
  }
}
</style>
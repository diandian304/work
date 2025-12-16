import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { clothingApi } from '@/api/clothing'
import { ElMessage } from 'element-plus'

export const useClothingStore = defineStore('clothing', () => {
  // 状态
  const clothingItems = ref([])
  const favorites = ref([])
  const loading = ref(false)
  const filters = ref({
    category: '',
    color: '',
    season: '',
    style: '',
    search: ''
  })
  const pagination = ref({
    page: 1,
    pageSize: 12,
    total: 0
  })

  // 计算属性
  const filteredItems = computed(() => {
    let items = clothingItems.value

    if (filters.value.category) {
      items = items.filter(item => item.category === filters.value.category)
    }

    if (filters.value.color) {
      items = items.filter(item => item.color === filters.value.color)
    }

    if (filters.value.season) {
      items = items.filter(item => 
        item.tags.some(tag => 
          tag.tag_type === 'season' && tag.tag_value === filters.value.season
        )
      )
    }

    if (filters.value.style) {
      items = items.filter(item => 
        item.tags.some(tag => 
          tag.tag_type === 'style' && tag.tag_value === filters.value.style
        )
      )
    }

    if (filters.value.search) {
      const searchTerm = filters.value.search.toLowerCase()
      items = items.filter(item => 
        item.name.toLowerCase().includes(searchTerm) ||
        item.description?.toLowerCase().includes(searchTerm) ||
        item.brand?.toLowerCase().includes(searchTerm)
      )
    }

    return items
  })

  const favoriteIds = computed(() => 
    favorites.value.map(fav => fav.clothing_item_id)
  )

  // 动作
  const fetchClothingItems = async (params = {}) => {
    try {
      loading.value = true
      const response = await clothingApi.getClothingList({
        skip: (pagination.value.page - 1) * pagination.value.pageSize,
        limit: pagination.value.pageSize,
        ...filters.value,
        ...params
      })
      
      clothingItems.value = response.data
      return response.data
    } catch (error) {
      ElMessage.error('获取服装列表失败')
      console.error('获取服装列表失败:', error)
      return []
    } finally {
      loading.value = false
    }
  }

  const uploadClothing = async (clothingData) => {
    try {
      loading.value = true
      const response = await clothingApi.uploadClothing(clothingData)
      
      clothingItems.value.unshift(response.data)
      ElMessage.success('服装上传成功')
      return response.data
    } catch (error) {
      ElMessage.error(error.response?.data?.detail || '上传失败')
      return null
    } finally {
      loading.value = false
    }
  }

  const updateClothing = async (id, clothingData) => {
    try {
      loading.value = true
      const response = await clothingApi.updateClothing(id, clothingData)
      
      const index = clothingItems.value.findIndex(item => item.id === id)
      if (index !== -1) {
        clothingItems.value[index] = response.data
      }
      
      ElMessage.success('服装信息更新成功')
      return response.data
    } catch (error) {
      ElMessage.error(error.response?.data?.detail || '更新失败')
      return null
    } finally {
      loading.value = false
    }
  }

  const deleteClothing = async (id) => {
    try {
      loading.value = true
      await clothingApi.deleteClothing(id)
      
      clothingItems.value = clothingItems.value.filter(item => item.id !== id)
      ElMessage.success('服装删除成功')
      return true
    } catch (error) {
      ElMessage.error(error.response?.data?.detail || '删除失败')
      return false
    } finally {
      loading.value = false
    }
  }

  const addClothingTag = async (clothingId, tagData) => {
    try {
      const response = await clothingApi.addClothingTag(clothingId, tagData)
      
      const item = clothingItems.value.find(item => item.id === clothingId)
      if (item) {
        item.tags.push(response.data)
      }
      
      ElMessage.success('标签添加成功')
      return response.data
    } catch (error) {
      ElMessage.error(error.response?.data?.detail || '添加标签失败')
      return null
    }
  }

  const fetchFavorites = async () => {
    try {
      const response = await clothingApi.getFavorites()
      favorites.value = response.data
      return response.data
    } catch (error) {
      ElMessage.error('获取收藏列表失败')
      console.error('获取收藏列表失败:', error)
      return []
    }
  }

  const addToFavorites = async (clothingItemId) => {
    try {
      const response = await clothingApi.addToFavorites({ clothing_item_id: clothingItemId })
      favorites.value.push(response.data)
      ElMessage.success('已添加到收藏')
      return response.data
    } catch (error) {
      ElMessage.error(error.response?.data?.detail || '添加收藏失败')
      return null
    }
  }

  const removeFromFavorites = async (favoriteId) => {
    try {
      await clothingApi.removeFromFavorites(favoriteId)
      favorites.value = favorites.value.filter(fav => fav.id !== favoriteId)
      ElMessage.success('已从收藏中移除')
      return true
    } catch (error) {
      ElMessage.error(error.response?.data?.detail || '移除收藏失败')
      return false
    }
  }

  const setFilters = (newFilters) => {
    filters.value = { ...filters.value, ...newFilters }
    pagination.value.page = 1
  }

  const clearFilters = () => {
    filters.value = {
      category: '',
      color: '',
      season: '',
      style: '',
      search: ''
    }
    pagination.value.page = 1
  }

  const setPagination = (newPagination) => {
    pagination.value = { ...pagination.value, ...newPagination }
  }

  const isFavorite = (clothingItemId) => {
    return favoriteIds.value.includes(clothingItemId)
  }

  return {
    // 状态
    clothingItems,
    favorites,
    loading,
    filters,
    pagination,
    
    // 计算属性
    filteredItems,
    favoriteIds,
    
    // 动作
    fetchClothingItems,
    uploadClothing,
    updateClothing,
    deleteClothing,
    addClothingTag,
    fetchFavorites,
    addToFavorites,
    removeFromFavorites,
    setFilters,
    clearFilters,
    setPagination,
    isFavorite
  }
})

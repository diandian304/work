import api, { uploadApi } from './index'

export const clothingApi = {
  // 上传服装
  uploadClothing: (clothingData, onUploadProgress) => {
    const config = onUploadProgress ? {
      onUploadProgress: (progressEvent) => {
        if (progressEvent.total) {
          const percentCompleted = Math.round((progressEvent.loaded * 100) / progressEvent.total)
          onUploadProgress(percentCompleted)
        }
      }
    } : {}
    return uploadApi.post('/clothing/upload', clothingData, config)
  },
  
  // 获取服装列表
  getClothingList: (params) => api.get('/clothing/list', { params }),
  
  // 获取单个服装详情
  getClothingItem: (id) => api.get(`/clothing/${id}`),
  
  // 更新服装信息
  updateClothing: (id, clothingData) => api.put(`/clothing/${id}`, clothingData),
  
  // 删除服装
  deleteClothing: (id) => api.delete(`/clothing/${id}`),
  
  // 添加服装标签
  addClothingTag: (clothingId, tagData) => api.post(`/clothing/${clothingId}/tags`, tagData),
  
  // 获取服装标签
  getClothingTags: (clothingId) => api.get(`/clothing/${clothingId}/tags`),
  
  // 添加到收藏
  addToFavorites: (favoriteData) => api.post('/clothing/favorites', favoriteData),
  
  // 获取收藏列表
  getFavorites: () => api.get('/clothing/favorites'),
  
  // 从收藏中移除
  removeFromFavorites: (favoriteId) => api.delete(`/clothing/favorites/${favoriteId}`),
  
  // 分析服装图片
  analyzeClothingImage: (formData) => {
    // FormData会自动设置正确的Content-Type（包括boundary），不应该手动设置
    return api.post('/clothing/analyze', formData)
  },
  
  // 获取服装分类
  getClothingCategories: () => api.get('/clothing/categories'),
  
  // 获取标签选项
  getTagOptions: () => api.get('/clothing/tags/options'),
  
  // ========== 组合（Outfit）相关API ==========
  // 创建组合
  createOutfit: (outfitData) => {
    return api.post('/clothing/outfits', outfitData)
  },
  
  // 获取组合列表
  getOutfits: () => api.get('/clothing/outfits'),
  
  // 获取组合详情
  getOutfit: (outfitId) => api.get(`/clothing/outfits/${outfitId}`),
  
  // 更新组合
  updateOutfit: (outfitId, outfitData) => {
    return api.put(`/clothing/outfits/${outfitId}`, outfitData)
  },
  
  // 删除组合
  deleteOutfit: (outfitId) => api.delete(`/clothing/outfits/${outfitId}`)
}

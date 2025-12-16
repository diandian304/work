import api, { uploadApi } from './index'

export const recommendationApi = {
  // 智能推荐
  getSmartRecommendations: (requestData) => api.post('/recommendation/smart', requestData),
  
  // 穿搭灵感（使用图片URL）
  getInspirationRecommendations: (requestData) => api.post('/recommendation/inspiration', requestData),
  
  // 分析图片并获取推荐（上传文件）
  analyzeAndRecommendFromImage: (formData) => {
    // FormData会自动设置正确的Content-Type（包括boundary），不应该手动设置
    return uploadApi.post('/recommendation/inspiration/analyze', formData)
  },
  
  // 获取推荐历史
  getRecommendationHistory: () => api.get('/recommendation/history'),
  
  // 提交推荐反馈
  submitFeedback: (feedbackData) => api.post('/recommendation/feedback', feedbackData),
  
  // 基于分析结果刷新推荐
  refreshRecommendationsFromAnalysis: (analysisData) => api.post('/recommendation/inspiration/refresh', analysisData),
  
  // 保存分类纠正记录
  saveClassificationCorrection: (correctionData) => api.post('/recommendation/inspiration/correct', correctionData)
}

<template>
  <div class="settings">
    <div class="page-header">
      <h1>
        <i class="fas fa-cog mr-2"></i>
        设置
      </h1>
      <p>管理您的账户和系统设置</p>
    </div>
    
    <div class="page-content">
      <div class="settings-grid">
        <!-- 账户设置卡片 -->
        <el-card class="settings-card" shadow="hover">
          <template #header>
            <div class="card-header">
              <i class="fas fa-user-circle"></i>
              <span>账户设置</span>
            </div>
          </template>
          <div class="settings-content">
            <div class="settings-item" v-if="userStore.isLoggedIn">
              <div class="item-info">
                <div class="item-icon">
                  <i class="fas fa-user"></i>
                </div>
                <div class="item-details">
                  <div class="item-title">当前账号</div>
                  <div class="item-value">{{ userStore.userInfo?.username || '未登录' }}</div>
                </div>
              </div>
            </div>
            
            <div class="settings-actions">
              <el-button 
                type="primary" 
                @click="handleSwitchAccount"
                class="action-button"
                :disabled="!userStore.isLoggedIn"
              >
                <i class="fas fa-exchange-alt mr-1"></i>
                切换账号
              </el-button>
              
              <el-button 
                type="danger" 
                @click="handleLogout"
                class="action-button"
                :disabled="!userStore.isLoggedIn"
              >
                <i class="fas fa-sign-out-alt mr-1"></i>
                退出登录
              </el-button>
            </div>
          </div>
        </el-card>
        
        <!-- 系统与帮助卡片 -->
        <el-card class="settings-card" shadow="hover">
          <template #header>
            <div class="card-header">
              <i class="fas fa-info-circle"></i>
              <span>系统与帮助</span>
            </div>
          </template>
          <div class="settings-content">
            <!-- 系统状态 -->
            <div class="help-section">
              <div class="section-title">
                <i class="fas fa-server"></i>
                系统状态
              </div>
              <div class="section-content">
                <div class="status-item">
                  <span class="status-label">版本:</span>
                  <span class="status-value">v1.0.0</span>
                </div>
                <div class="status-item">
                  <span class="status-label">服务状态:</span>
                  <span class="status-value status-online">
                    <i class="fas fa-circle"></i>
                    正常运行
                  </span>
                </div>
              </div>
            </div>
            
            <!-- 技术支持 -->
            <div class="help-section">
              <div class="section-title">
                <i class="fas fa-headset"></i>
                技术支持
              </div>
              <div class="section-content">
                <div class="contact-item">
                  <i class="fas fa-envelope"></i>
                  <span>反馈邮箱: </span>
                  <a href="mailto:3147502056@qq.com" class="contact-link">3147502056@qq.com</a>
                </div>
                <div class="contact-item">
                  <i class="fas fa-clock"></i>
                  <span>服务时间: 工作日 9:00-18:00</span>
                </div>
              </div>
            </div>
            
            <!-- 隐私保护 -->
            <div class="help-section">
              <div class="section-title">
                <i class="fas fa-shield-alt"></i>
                隐私保护
              </div>
              <div class="section-content">
                <ul class="privacy-list">
                  <li>
                    <i class="fas fa-check-circle"></i>
                    我们仅收集必要的位置信息用于系统服务
                  </li>
                  <li>
                    <i class="fas fa-check-circle"></i>
                    所有数据均进行加密处理
                  </li>
                  <li>
                    <i class="fas fa-check-circle"></i>
                    不会将您的信息分享给第三方
                  </li>
                </ul>
              </div>
            </div>
            
            <!-- 使用说明 -->
            <div class="help-section">
              <div class="section-title">
                <i class="fas fa-book"></i>
                使用说明
              </div>
              <div class="section-content">
                <div class="notice-box">
                  <i class="fas fa-graduation-cap"></i>
                  <p>莆田学院-智能科学与技术-陈涵祯</p>
                </div>
              </div>
            </div>
          </div>
        </el-card>
      </div>
      
      <!-- 未登录提示 -->
      <div v-if="!userStore.isLoggedIn" class="login-prompt">
        <el-empty description="请先登录以使用设置功能">
          <el-button type="primary" @click="goToLogin">
            <i class="fas fa-sign-in-alt mr-1"></i>
            前往登录
          </el-button>
        </el-empty>
      </div>
    </div>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'
import { useUserStore } from '@/store/user'
import { ElMessage, ElMessageBox } from 'element-plus'

const router = useRouter()
const userStore = useUserStore()

// 切换账号
const handleSwitchAccount = () => {
  ElMessageBox.confirm(
    '切换账号将退出当前登录，是否继续？',
    '确认切换账号',
    {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    }
  ).then(() => {
    userStore.logout()
    router.push('/profile')
    ElMessage.success('已退出登录，请重新登录')
  }).catch(() => {
    // 用户取消
  })
}

// 退出登录
const handleLogout = () => {
  ElMessageBox.confirm(
    '确定要退出登录吗？',
    '确认退出',
    {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    }
  ).then(() => {
    userStore.logout()
    router.push('/')
    ElMessage.success('已退出登录')
  }).catch(() => {
    // 用户取消
  })
}

// 前往登录
const goToLogin = () => {
  router.push('/profile')
}
</script>

<style lang="scss" scoped>
.settings {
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

.settings-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 32px;
  
  @media (max-width: 768px) {
    grid-template-columns: 1fr;
  }
}

.settings-card {
  border-radius: 24px;
  border: 2px solid transparent;
  background: linear-gradient(135deg, #ffffff 0%, #fff9f0 100%);
  box-shadow: 0 8px 32px rgba(168, 230, 207, 0.2);
  transition: all 0.3s ease;
  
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
}

.settings-content {
  .settings-item {
    margin-bottom: 24px;
    padding: 20px;
    background: linear-gradient(135deg, #fff9f0 0%, #ffffff 100%);
    border-radius: 12px;
    border: 1px solid rgba(168, 230, 207, 0.3);
    
    .item-info {
      display: flex;
      align-items: center;
      gap: 16px;
      
      .item-icon {
        width: 48px;
        height: 48px;
        border-radius: 50%;
        background: linear-gradient(135deg, #ffd1dc 0%, #a8e6cf 100%);
        display: flex;
        align-items: center;
        justify-content: center;
        
        i {
          font-size: 24px;
          color: #ffffff;
        }
      }
      
      .item-details {
        flex: 1;
        
        .item-title {
          font-size: 14px;
          color: #8a8a8a;
          margin-bottom: 4px;
        }
        
        .item-value {
          font-size: 18px;
          font-weight: 600;
          color: #5a5a5a;
        }
      }
    }
  }
  
  .settings-actions {
    display: flex;
    flex-direction: column;
    gap: 12px;
    
    .action-button {
      width: 100%;
      height: 48px;
      font-size: 16px;
      font-weight: 600;
      border-radius: 12px;
      
      &.el-button--primary {
        background: linear-gradient(135deg, #a8e6cf 0%, #92d4bd 100%);
        border: none;
        
        &:hover:not(:disabled) {
          background: linear-gradient(135deg, #92d4bd 0%, #7fc4aa 100%);
        }
      }
      
      &.el-button--danger {
        background: linear-gradient(135deg, #ffb3c6 0%, #ff9bb8 100%);
        border: none;
        
        &:hover:not(:disabled) {
          background: linear-gradient(135deg, #ff9bb8 0%, #ff83a3 100%);
        }
      }
      
      &:disabled {
        opacity: 0.5;
        cursor: not-allowed;
      }
    }
  }
}

.help-section {
  margin-bottom: 32px;
  padding-bottom: 24px;
  border-bottom: 1px solid rgba(168, 230, 207, 0.3);
  
  &:last-child {
    border-bottom: none;
    margin-bottom: 0;
    padding-bottom: 0;
  }
  
  .section-title {
    display: flex;
    align-items: center;
    gap: 10px;
    font-size: 20px;
    font-weight: 700;
    color: #5a5a5a;
    margin-bottom: 16px;
    
    i {
      color: #a8e6cf;
      font-size: 22px;
    }
  }
  
  .section-content {
    padding-left: 32px;
    
    .status-item {
      display: flex;
      align-items: center;
      gap: 12px;
      margin-bottom: 12px;
      font-size: 16px;
      
      .status-label {
        color: #8a8a8a;
        font-weight: 500;
        min-width: 100px;
      }
      
      .status-value {
        color: #5a5a5a;
        font-weight: 600;
        
        &.status-online {
          color: #67c23a;
          display: flex;
          align-items: center;
          gap: 6px;
          
          i {
            font-size: 10px;
            animation: pulse 2s infinite;
          }
        }
      }
    }
    
    .contact-item {
      display: flex;
      align-items: center;
      gap: 10px;
      margin-bottom: 12px;
      font-size: 16px;
      color: #5a5a5a;
      
      i {
        color: #a8e6cf;
        width: 20px;
      }
      
      .contact-link {
        color: #a8e6cf;
        text-decoration: none;
        font-weight: 600;
        
        &:hover {
          color: #92d4bd;
          text-decoration: underline;
        }
      }
    }
    
    .privacy-list {
      list-style: none;
      padding: 0;
      
      li {
        display: flex;
        align-items: flex-start;
        gap: 10px;
        margin-bottom: 12px;
        font-size: 16px;
        color: #5a5a5a;
        line-height: 1.6;
        
        i {
          color: #67c23a;
          margin-top: 4px;
          flex-shrink: 0;
        }
      }
    }
    
    .notice-box {
      padding: 20px;
      background: linear-gradient(135deg, #fff4b3 0%, #ffe8a3 100%);
      border-radius: 12px;
      border-left: 4px solid #ffb3c6;
      
      display: flex;
      align-items: flex-start;
      gap: 12px;
      
      i {
        color: #8a6a3d;
        font-size: 24px;
        margin-top: 2px;
      }
      
      p {
        color: #8a6a3d;
        font-size: 16px;
        line-height: 1.6;
        margin: 0;
        font-weight: 500;
      }
    }
  }
}

.login-prompt {
  margin-top: 40px;
  text-align: center;
  
  .el-button {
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

@keyframes pulse {
  0%, 100% {
    opacity: 1;
  }
  50% {
    opacity: 0.5;
  }
}

.mr-1 {
  margin-right: 4px;
}

.mr-2 {
  margin-right: 8px;
}
</style>


<template>
  <div class="dashboard">
    <!-- 导航栏 -->
    <nav class="navbar">
      <div class="nav-container">
        <div class="nav-brand">
          <h2>智能穿搭推荐系统</h2>
        </div>
        <div class="nav-menu">
          <router-link to="/clothing" class="nav-link">服装管理</router-link>
          <router-link to="/recommendation" class="nav-link">智能推荐</router-link>
          <router-link to="/inspiration" class="nav-link">穿搭灵感</router-link>
          <div class="user-menu">
            <el-dropdown @command="handleUserCommand">
              <span class="user-info">
                <el-icon><User /></el-icon>
                {{ userStore.userInfo?.username }}
                <el-icon><ArrowDown /></el-icon>
              </span>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item command="profile">个人中心</el-dropdown-item>
                  <el-dropdown-item command="logout" divided>退出登录</el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
          </div>
        </div>
      </div>
    </nav>

    <!-- 主要内容 -->
    <main class="main-content">
      <div class="container">
        <!-- 欢迎区域 -->
        <section class="welcome-section">
          <div class="welcome-content">
            <h1>欢迎回来，{{ userStore.userInfo?.username }}！</h1>
            <p>今天想穿什么呢？让我为您推荐一些搭配吧</p>
          </div>
          <div class="weather-info">
            <el-icon size="24" color="var(--primary-color)">
              <Sunny />
            </el-icon>
            <div class="weather-details">
              <span class="temperature">22°C</span>
              <span class="weather-desc">晴朗</span>
            </div>
          </div>
        </section>

        <!-- 快速操作 -->
        <section class="quick-actions">
          <h3>快速操作</h3>
          <div class="action-grid">
            <router-link to="/recommendation" class="action-card">
              <div class="action-icon">
                <el-icon size="32" color="var(--primary-color)">
                  <Magic />
                </el-icon>
              </div>
              <h4>智能推荐</h4>
              <p>根据天气和场合推荐穿搭</p>
            </router-link>
            
            <router-link to="/clothing" class="action-card">
              <div class="action-icon">
                <el-icon size="32" color="var(--secondary-color)">
                  <Picture />
                </el-icon>
              </div>
              <h4>服装管理</h4>
              <p>管理您的服装收藏</p>
            </router-link>
            
            <router-link to="/inspiration" class="action-card">
              <div class="action-icon">
                <el-icon size="32" color="var(--tertiary-color)">
                  <Camera />
                </el-icon>
              </div>
              <h4>穿搭灵感</h4>
              <p>上传图片获取搭配建议</p>
            </router-link>
          </div>
        </section>

        <!-- 最近推荐 -->
        <section class="recent-recommendations">
          <h3>最近推荐</h3>
          <div class="recommendations-grid">
            <div class="recommendation-card" v-for="rec in recentRecommendations" :key="rec.id">
              <div class="rec-image">
                <img :src="rec.image" :alt="rec.name" />
              </div>
              <div class="rec-content">
                <h4>{{ rec.name }}</h4>
                <p>{{ rec.description }}</p>
                <div class="rec-tags">
                  <span class="tag" v-for="tag in rec.tags" :key="tag">{{ tag }}</span>
                </div>
              </div>
            </div>
          </div>
        </section>

        <!-- 统计信息 -->
        <section class="stats-section">
          <h3>我的统计</h3>
          <div class="stats-grid">
            <div class="stat-card">
              <div class="stat-icon">
                <el-icon size="24" color="var(--primary-color)">
                  <Picture />
                </el-icon>
              </div>
              <div class="stat-content">
                <span class="stat-number">24</span>
                <span class="stat-label">服装数量</span>
              </div>
            </div>
            
            <div class="stat-card">
              <div class="stat-icon">
                <el-icon size="24" color="var(--secondary-color)">
                  <Star />
                </el-icon>
              </div>
              <div class="stat-content">
                <span class="stat-number">12</span>
                <span class="stat-label">收藏数量</span>
              </div>
            </div>
            
            <div class="stat-card">
              <div class="stat-icon">
                <el-icon size="24" color="var(--tertiary-color)">
                  <Magic />
                </el-icon>
              </div>
              <div class="stat-content">
                <span class="stat-number">8</span>
                <span class="stat-label">推荐次数</span>
              </div>
            </div>
            
            <div class="stat-card">
              <div class="stat-icon">
                <el-icon size="24" color="var(--accent-color)">
                  <User />
                </el-icon>
              </div>
              <div class="stat-content">
                <span class="stat-number">5</span>
                <span class="stat-label">试衣次数</span>
              </div>
            </div>
          </div>
        </section>
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { 
  User, ArrowDown, Sunny, Magic, Picture, Camera, Star 
} from '@element-plus/icons-vue'
import { useUserStore } from '@/store/user'
import { ElMessage } from 'element-plus'

const router = useRouter()
const userStore = useUserStore()

// 最近推荐数据
const recentRecommendations = ref([
  {
    id: 1,
    name: '春季休闲搭配',
    description: '适合20-25°C的日常穿搭',
    image: 'https://via.placeholder.com/200x200',
    tags: ['春季', '休闲', '日常']
  },
  {
    id: 2,
    name: '商务正装',
    description: '适合正式场合的穿搭',
    image: 'https://via.placeholder.com/200x200',
    tags: ['正式', '商务', '优雅']
  },
  {
    id: 3,
    name: '约会穿搭',
    description: '浪漫优雅的约会造型',
    image: 'https://via.placeholder.com/200x200',
    tags: ['约会', '浪漫', '优雅']
  }
])

// 处理用户菜单命令
const handleUserCommand = (command) => {
  switch (command) {
    case 'profile':
      router.push('/profile')
      break
    case 'logout':
      userStore.logout()
      router.push('/')
      break
  }
}

onMounted(() => {
  // 初始化数据
  console.log('Dashboard mounted')
})
</script>

<style lang="scss" scoped>
.dashboard {
  min-height: 100vh;
  background: var(--bg-color);
}

.navbar {
  background: var(--bg-color-light);
  box-shadow: var(--shadow-light);
  position: sticky;
  top: 0;
  z-index: 100;
}

.nav-container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 var(--spacing-base);
  display: flex;
  justify-content: space-between;
  align-items: center;
  height: 64px;
}

.nav-brand h2 {
  color: var(--primary-color);
  font-size: var(--font-size-xl);
  font-weight: 600;
}

.nav-menu {
  display: flex;
  gap: var(--spacing-lg);
  align-items: center;
}

.nav-link {
  color: var(--text-color);
  font-weight: 500;
  transition: color var(--transition-fast);
  
  &:hover {
    color: var(--primary-color);
  }
}

.user-menu {
  .user-info {
    display: flex;
    align-items: center;
    gap: var(--spacing-xs);
    color: var(--text-color);
    cursor: pointer;
    padding: var(--spacing-xs) var(--spacing-sm);
    border-radius: var(--border-radius-base);
    transition: background-color var(--transition-fast);
    
    &:hover {
      background: var(--bg-color-dark);
    }
  }
}

.main-content {
  padding: var(--spacing-xl) 0;
}

.container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 var(--spacing-base);
}

.welcome-section {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: var(--gradient-soft);
  padding: var(--spacing-xl);
  border-radius: var(--border-radius-lg);
  margin-bottom: var(--spacing-xl);
  
  h1 {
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

.weather-info {
  display: flex;
  align-items: center;
  gap: var(--spacing-sm);
  background: var(--bg-color-light);
  padding: var(--spacing-base);
  border-radius: var(--border-radius-base);
  box-shadow: var(--shadow-light);
}

.weather-details {
  display: flex;
  flex-direction: column;
  
  .temperature {
    font-size: var(--font-size-lg);
    font-weight: 600;
    color: var(--text-color-dark);
  }
  
  .weather-desc {
    font-size: var(--font-size-sm);
    color: var(--text-color-light);
  }
}

.quick-actions, .recent-recommendations, .stats-section {
  margin-bottom: var(--spacing-xl);
  
  h3 {
    font-size: var(--font-size-2xl);
    font-weight: 600;
    color: var(--text-color-dark);
    margin-bottom: var(--spacing-lg);
  }
}

.action-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: var(--spacing-lg);
}

.action-card {
  background: var(--bg-color-light);
  padding: var(--spacing-xl);
  border-radius: var(--border-radius-lg);
  box-shadow: var(--shadow-light);
  text-align: center;
  text-decoration: none;
  color: inherit;
  transition: all var(--transition-base);
  
  &:hover {
    transform: translateY(-4px);
    box-shadow: var(--shadow-medium);
  }
}

.action-icon {
  margin-bottom: var(--spacing-base);
}

.action-card h4 {
  font-size: var(--font-size-lg);
  font-weight: 600;
  color: var(--text-color-dark);
  margin-bottom: var(--spacing-sm);
}

.action-card p {
  color: var(--text-color-light);
  font-size: var(--font-size-sm);
}

.recommendations-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: var(--spacing-lg);
}

.recommendation-card {
  background: var(--bg-color-light);
  border-radius: var(--border-radius-lg);
  box-shadow: var(--shadow-light);
  overflow: hidden;
  transition: all var(--transition-base);
  
  &:hover {
    transform: translateY(-2px);
    box-shadow: var(--shadow-medium);
  }
}

.rec-image {
  width: 100%;
  height: 150px;
  overflow: hidden;
  
  img {
    width: 100%;
    height: 100%;
    object-fit: cover;
  }
}

.rec-content {
  padding: var(--spacing-base);
  
  h4 {
    font-size: var(--font-size-base);
    font-weight: 600;
    color: var(--text-color-dark);
    margin-bottom: var(--spacing-xs);
  }
  
  p {
    color: var(--text-color-light);
    font-size: var(--font-size-sm);
    margin-bottom: var(--spacing-sm);
  }
}

.rec-tags {
  display: flex;
  gap: var(--spacing-xs);
  flex-wrap: wrap;
}

.tag {
  background: var(--primary-color);
  color: var(--text-color-white);
  padding: var(--spacing-xs) var(--spacing-sm);
  border-radius: var(--border-radius-sm);
  font-size: var(--font-size-xs);
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: var(--spacing-lg);
}

.stat-card {
  background: var(--bg-color-light);
  padding: var(--spacing-lg);
  border-radius: var(--border-radius-lg);
  box-shadow: var(--shadow-light);
  display: flex;
  align-items: center;
  gap: var(--spacing-base);
}

.stat-icon {
  flex-shrink: 0;
}

.stat-content {
  display: flex;
  flex-direction: column;
  
  .stat-number {
    font-size: var(--font-size-2xl);
    font-weight: 600;
    color: var(--text-color-dark);
  }
  
  .stat-label {
    font-size: var(--font-size-sm);
    color: var(--text-color-light);
  }
}

@media (max-width: 768px) {
  .welcome-section {
    flex-direction: column;
    gap: var(--spacing-base);
    text-align: center;
  }
  
  .nav-menu {
    gap: var(--spacing-base);
  }
  
  .action-grid {
    grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  }
}
</style>

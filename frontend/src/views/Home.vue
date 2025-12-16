<template>
  <div class="home">
    <!-- 导航栏 -->
    <nav class="navbar">
      <div class="nav-container">
        <div class="nav-brand">
          <i class="fas fa-tshirt brand-icon"></i>
          <h1>智能服装个性化推荐系统</h1>
        </div>
      </div>
    </nav>

    <!-- 滚动文字提示 -->
    <div class="marquee-banner">
      <div class="marquee-content">
        <i class="fas fa-fire marquee-icon"></i>
        <span class="marquee-text">今日已有 2387 人生成专属穿搭</span>
        <i class="fas fa-fire marquee-icon"></i>
        <span class="marquee-text">今日已有 2388 人生成专属穿搭</span>
        <i class="fas fa-fire marquee-icon"></i>
        <span class="marquee-text">今日已有 2389 人生成专属穿搭</span>
      </div>
    </div>

    <!-- 主要内容区域 -->
    <main class="main-content">
      <!-- 欢迎标题区域 -->
      <div class="welcome-section">
        <h2 class="welcome-title">
          <i class="fas fa-magic title-icon"></i>
          欢迎来到智能服装个性化推荐系统
        </h2>
        <p class="welcome-subtitle">
          让AI成为您的专属时尚顾问，打造属于您的完美穿搭
        </p>
      </div>

      <!-- 图片滚动区域 -->
      <div class="image-gallery-section">
        <div class="section-header">
          <i class="fas fa-images section-icon"></i>
          <h3 class="section-title">时尚穿搭灵感</h3>
        </div>
        
        <!-- 滚动容器 -->
        <div class="gallery-container">
          <div class="gallery-scroll">
            <!-- 图片卡片1 - 商务正式 -->
            <div class="image-card">
              <img src="https://images.pexels.com/photos/1040945/pexels-photo-1040945.jpeg?auto=compress&cs=tinysrgb&w=400&h=500&fit=crop" 
                   alt="商务正式穿搭" />
              <div class="image-overlay">
                <div class="overlay-content">
                  <i class="fas fa-briefcase overlay-icon"></i>
                  <p class="overlay-title">商务正式</p>
                  <p class="overlay-desc">专业职场穿搭</p>
                </div>
              </div>
            </div>

            <!-- 图片卡片2 - 休闲日常 -->
            <div class="image-card">
              <img src="https://images.unsplash.com/photo-1487412720507-e7ab37603c6f?w=400&h=500&fit=crop" 
                   alt="休闲日常穿搭" />
              <div class="image-overlay">
                <div class="overlay-content">
                  <i class="fas fa-sun overlay-icon"></i>
                  <p class="overlay-title">休闲日常</p>
                  <p class="overlay-desc">舒适自在风格</p>
                </div>
              </div>
            </div>

            <!-- 图片卡片3 - 时尚潮流 -->
            <div class="image-card">
              <img src="https://images.pexels.com/photos/914929/pexels-photo-914929.jpeg?auto=compress&cs=tinysrgb&w=400&h=500&fit=crop" 
                   alt="时尚潮流穿搭" />
              <div class="image-overlay">
                <div class="overlay-content">
                  <i class="fas fa-star overlay-icon"></i>
                  <p class="overlay-title">时尚潮流</p>
                  <p class="overlay-desc">个性前卫搭配</p>
                </div>
              </div>
            </div>

            <!-- 图片卡片4 - 约会浪漫 -->
            <div class="image-card">
              <img src="https://images.unsplash.com/photo-1490578474895-699cd4e2cf59?w=400&h=500&fit=crop" 
                   alt="约会浪漫穿搭" />
              <div class="image-overlay">
                <div class="overlay-content">
                  <i class="fas fa-heart overlay-icon"></i>
                  <p class="overlay-title">约会浪漫</p>
                  <p class="overlay-desc">优雅迷人风格</p>
                </div>
              </div>
            </div>

            <!-- 图片卡片5 - 运动活力 -->
            <div class="image-card">
              <img src="https://images.pexels.com/photos/920382/pexels-photo-920382.jpeg?auto=compress&cs=tinysrgb&w=400&h=500&fit=crop" 
                   alt="运动活力穿搭" />
              <div class="image-overlay">
                <div class="overlay-content">
                  <i class="fas fa-running overlay-icon"></i>
                  <p class="overlay-title">运动活力</p>
                  <p class="overlay-desc">健康动感风格</p>
                </div>
              </div>
            </div>

            <!-- 图片卡片6 - 晚宴正式 -->
            <div class="image-card">
              <img src="https://images.pexels.com/photos/1499327/pexels-photo-1499327.jpeg?auto=compress&cs=tinysrgb&w=400&h=500&fit=crop" 
                   alt="晚宴正式穿搭" />
              <div class="image-overlay">
                <div class="overlay-content">
                  <i class="fas fa-glass-cheers overlay-icon"></i>
                  <p class="overlay-title">晚宴正式</p>
                  <p class="overlay-desc">华丽优雅风格</p>
                </div>
              </div>
            </div>

            <!-- 图片卡片7 - 街头潮流 -->
            <div class="image-card">
              <img src="https://images.pexels.com/photos/3217911/pexels-photo-3217911.jpeg?auto=compress&cs=tinysrgb&w=400&h=500&fit=crop" 
                   alt="街头潮流穿搭" />
              <div class="image-overlay">
                <div class="overlay-content">
                  <i class="fas fa-city overlay-icon"></i>
                  <p class="overlay-title">街头潮流</p>
                  <p class="overlay-desc">个性张扬风格</p>
                </div>
              </div>
            </div>

            <!-- 图片卡片8 - 度假休闲 -->
            <div class="image-card">
              <img src="https://images.pexels.com/photos/1457983/pexels-photo-1457983.jpeg?auto=compress&cs=tinysrgb&w=400&h=500&fit=crop" 
                   alt="度假休闲穿搭" />
              <div class="image-overlay">
                <div class="overlay-content">
                  <i class="fas fa-umbrella-beach overlay-icon"></i>
                  <p class="overlay-title">度假休闲</p>
                  <p class="overlay-desc">轻松惬意风格</p>
                </div>
              </div>
            </div>

            <!-- 重复图片以实现无缝滚动 -->
            <!-- 图片卡片1 - 商务正式 (重复) -->
            <div class="image-card">
              <img src="https://images.pexels.com/photos/1040945/pexels-photo-1040945.jpeg?auto=compress&cs=tinysrgb&w=400&h=500&fit=crop" 
                   alt="商务正式穿搭" />
              <div class="image-overlay">
                <div class="overlay-content">
                  <i class="fas fa-briefcase overlay-icon"></i>
                  <p class="overlay-title">商务正式</p>
                  <p class="overlay-desc">专业职场穿搭</p>
                </div>
              </div>
            </div>

            <!-- 图片卡片2 - 休闲日常 (重复) -->
            <div class="image-card">
              <img src="https://images.unsplash.com/photo-1487412720507-e7ab37603c6f?w=400&h=500&fit=crop" 
                   alt="休闲日常穿搭" />
              <div class="image-overlay">
                <div class="overlay-content">
                  <i class="fas fa-sun overlay-icon"></i>
                  <p class="overlay-title">休闲日常</p>
                  <p class="overlay-desc">舒适自在风格</p>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- 滚动提示 -->
        <div class="scroll-hint">
          <i class="fas fa-arrows-alt-h"></i>
          <span>左右滑动查看更多穿搭灵感</span>
        </div>
      </div>
    </main>

    <!-- 页脚 -->
    <footer class="footer">
      <div class="footer-content">
        <p>
          <i class="fas fa-copyright"></i>
          2026 智能服装个性化推荐系统. All rights reserved.
        </p>
      </div>
    </footer>
  </div>
</template>

<script setup>
// 无需额外的 script 逻辑
</script>

<style lang="scss" scoped>
/* 马卡龙配色变量 */
$macaron-teal: #a8e6cf;
$macaron-pink: #ffd1dc;
$macaron-dark: #5a5a5a;
$macaron-light: #8a8a8a;
$macaron-bg: #fefefe;
$macaron-gradient: linear-gradient(135deg, #c8e6d1 0%, #ffd1dc 100%);

.home {
  min-height: 100vh;
  background: $macaron-bg;
}

/* 导航栏 */
.navbar {
  background: white;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  position: sticky;
  top: 0;
  z-index: 100;
}

.nav-container {
  max-width: 100%;
  margin: 0 auto;
  padding: 0 24px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  height: 72px;
}

.nav-brand {
  display: flex;
  align-items: center;
  gap: 8px;

  .brand-icon {
    font-size: 40px;
    color: $macaron-teal;
  }

  h1 {
    font-size: 40px;
    font-weight: 700;
    color: $macaron-dark;
    margin: 0;
  }
}

/* 滚动文字提示 */
.marquee-banner {
  background: $macaron-gradient;
  padding: 8px 0;
  overflow: hidden;
  position: relative;
}

.marquee-content {
  display: flex;
  align-items: center;
  gap: 16px;
  animation: marquee 20s linear infinite;
  white-space: nowrap;
  width: fit-content;
}

.marquee-icon {
  color: #ff8fa3;
  font-size: 18px;
}

.marquee-text {
  font-size: 18px;
  font-weight: 700;
  color: $macaron-dark;
}

@keyframes marquee {
  0% {
    transform: translateX(100%);
  }
  100% {
    transform: translateX(-100%);
  }
}

/* 主要内容 */
.main-content {
  max-width: 100%;
  margin: 0 auto;
  padding: 24px 0;
}

/* 欢迎区域 */
.welcome-section {
  text-align: center;
  margin-bottom: 24px;
  padding: 0 24px;
}

.welcome-title {
  font-size: 48px;
  font-weight: 700;
  color: $macaron-dark;
  margin-bottom: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;

  .title-icon {
    color: $macaron-teal;
    font-size: 48px;
  }
}

.welcome-subtitle {
  font-size: 24px;
  font-weight: 600;
  color: $macaron-light;
  margin-bottom: 16px;
}

/* 图片画廊区域 */
.image-gallery-section {
  margin-bottom: 24px;
  padding: 0;
  min-height: calc(100vh - 200px);
  display: flex;
  flex-direction: column;
}

.section-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 16px;
  padding: 0 24px;

  .section-icon {
    font-size: 36px;
    color: $macaron-teal;
  }

  .section-title {
    font-size: 36px;
    font-weight: 700;
    color: $macaron-dark;
    margin: 0;
  }
}

/* 滚动容器 */
.gallery-container {
  overflow: hidden;
  position: relative;
  background: white;
  border-radius: 0;
  box-shadow: none;
  padding: 24px;
  flex: 1;
  display: flex;
  align-items: center;
}

.gallery-scroll {
  display: flex;
  gap: 24px;
  width: fit-content;
  animation: scroll 30s linear infinite;

  &:hover {
    animation-play-state: paused;
  }
}

@keyframes scroll {
  0% {
    transform: translateX(0);
  }
  100% {
    transform: translateX(-50%);
  }
}

/* 图片卡片 */
.image-card {
  flex-shrink: 0;
  width: 700px;
  height: 900px;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.2);
  position: relative;
  transition: transform 0.3s ease, box-shadow 0.3s ease;

  &:hover {
    transform: translateY(-10px) scale(1.05);
    box-shadow: 0 20px 40px rgba(0, 0, 0, 0.3);

    .image-overlay {
      opacity: 1;
    }
  }

  img {
    width: 100%;
    height: 100%;
    object-fit: cover;
  }
}

.image-overlay {
  position: absolute;
  inset: 0;
  background: linear-gradient(to top, rgba(0, 0, 0, 0.7) 0%, transparent 100%);
  opacity: 0;
  transition: opacity 0.3s ease;
  display: flex;
  align-items: flex-end;
}

.overlay-content {
  padding: 24px;
  color: white;

  .overlay-icon {
    font-size: 40px;
    margin-bottom: 12px;
  }

  .overlay-title {
    font-size: 32px;
    font-weight: 700;
    margin: 0 0 8px 0;
  }

  .overlay-desc {
    font-size: 20px;
    font-weight: 600;
    margin: 0;
  }
}

/* 滚动提示 */
.scroll-hint {
  text-align: center;
  margin-top: 16px;
  padding: 0 24px;
  color: $macaron-light;
  font-size: 18px;
  font-weight: 600;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
}

/* 页脚 */
.footer {
  margin-top: 64px;
  padding: 32px 0;
  background: #f8f8f8;
}

.footer-content {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 24px;
  text-align: center;

  p {
    color: $macaron-light;
    margin: 0;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    font-size: 14px;
  }
}

/* 响应式设计 */
@media (max-width: 768px) {
  .welcome-title {
    font-size: 36px;
    flex-direction: column;

    .title-icon {
      font-size: 36px;
    }
  }

  .welcome-subtitle {
    font-size: 20px;
    font-weight: 600;
  }

  .section-title {
    font-size: 28px;
    font-weight: 700;
  }
  
  .section-header .section-icon {
    font-size: 28px;
  }
  
  .marquee-text {
    font-size: 16px;
    font-weight: 700;
  }
  
  .scroll-hint {
    font-size: 16px;
    font-weight: 600;
  }

  .image-card {
    width: 320px;
    height: 400px;
  }
  
  .nav-brand {
    h1 {
      font-size: 28px;
      font-weight: 700;
    }
    
    .brand-icon {
      font-size: 28px;
    }
  }
  
  .overlay-content {
    .overlay-icon {
      font-size: 32px;
    }
    
    .overlay-title {
      font-size: 24px;
      font-weight: 700;
    }
    
    .overlay-desc {
      font-size: 16px;
      font-weight: 600;
    }
  }

  .nav-container {
    padding: 0 16px;
  }

  .main-content {
    padding: 32px 16px;
  }
}
</style>

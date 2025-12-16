<template>
  <aside class="sidebar">
    <div class="brand">
      <span class="brand-dot"></span>
      <span class="brand-text">智能穿搭</span>
    </div>

    <nav class="nav">
      <RouterLink to="/" class="nav-btn">首页</RouterLink>
      <RouterLink to="/clothing" class="nav-btn">衣柜管理</RouterLink>
      <RouterLink to="/recommendation" class="nav-btn">智能推荐</RouterLink>
      <RouterLink to="/inspiration" class="nav-btn">穿搭灵感</RouterLink>
      <RouterLink to="/profile" class="nav-btn">个人中心</RouterLink>
      <RouterLink to="/settings" class="nav-btn">设置</RouterLink>
    </nav>
  </aside>
</template>

<script setup>
import { RouterLink } from 'vue-router'
</script>

<style lang="scss" scoped>
.sidebar {
  width: 220px;
  min-height: 100vh;
  padding: 20px 16px;
  background: var(--bg-color-light);
  border-right: 1px solid var(--border-color);
  position: sticky;
  top: 0;
}

.brand {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 6px 16px 6px;
  border-bottom: 1px dashed var(--border-color);
  margin-bottom: 16px;

  .brand-dot {
    width: 12px;
    height: 12px;
    border-radius: 50%;
    background: var(--primary-color);
    box-shadow: var(--shadow-light);
  }
  .brand-text {
    font-size: 24px;
    font-weight: 700;
    color: var(--text-color-dark);
  }
}

.nav {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.nav-btn {
  display: block;
  width: 100%;
  padding: 12px 16px;
  border-radius: 10px;
  color: var(--text-color);
  background: transparent;
  transition: all var(--transition-fast);
  border: 1px solid transparent;
  font-size: 18px;
  font-weight: 600;

  &:hover {
    background: var(--primary-color-light);
    border-color: var(--primary-color);
    color: var(--text-color-dark);
    transform: translateY(-1px);
    box-shadow: var(--shadow-light);
  }

  &.router-link-active {
    background: var(--primary-color);
    color: var(--text-color-dark);
    border-color: var(--primary-color-dark);
    box-shadow: var(--shadow-light);
  }
}
</style>



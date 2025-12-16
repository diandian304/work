/**
 * Vite配置文件
 * 配置Vue3项目的构建和开发服务器
 * 包含自动导入、代理配置、构建优化等
 */
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import AutoImport from 'unplugin-auto-import/vite'
import Components from 'unplugin-vue-components/vite'
import { ElementPlusResolver } from 'unplugin-vue-components/resolvers'
import { resolve } from 'path'

export default defineConfig({
  // ==================== 插件配置 ====================
  plugins: [
    // Vue3插件
    vue(),
    
    // 自动导入插件，自动导入Vue、Vue Router、Pinia等
    AutoImport({
      resolvers: [ElementPlusResolver()],  // Element Plus自动导入解析器
      imports: ['vue', 'vue-router', 'pinia'],  // 自动导入的库
      dts: true  // 生成类型声明文件
    }),
    
    // 组件自动导入插件，自动导入Element Plus组件
    Components({
      resolvers: [ElementPlusResolver()],  // Element Plus组件解析器
      dts: true  // 生成类型声明文件
    })
  ],
  
  // ==================== 路径解析配置 ====================
  resolve: {
    alias: {
      '@': resolve(__dirname, 'src')  // 设置@别名指向src目录
    }
  },
  
  // ==================== 开发服务器配置 ====================
  server: {
    port: 5173,        // 开发服务器端口
    host: '0.0.0.0',   // 允许外部访问
    open: true,        // 自动打开浏览器
    
    // 代理配置，将API请求转发到后端
    proxy: {
      '/api': {
        target: 'http://localhost:8000',  // 后端服务器地址（更换为自己的后端地址）
        changeOrigin: true,               // 允许跨域
        secure: false,                    // 如果是https接口，需要配置这个参数
        rewrite: (path) => path.replace(/^\/api/, '/api')  // 重写路径
      }
    }
  },
  
  // ==================== 构建配置 ====================
  build: {
    outDir: 'dist',           // 构建输出目录
    sourcemap: false,         // 不生成sourcemap（生产环境）
    minify: 'terser',         // 使用terser压缩代码
    
    // Rollup配置
    rollupOptions: {
      output: {
        // 分包配置，将第三方库单独打包以提高加载性能
        manualChunks: {
          'element-plus': ['element-plus'],                    // Element Plus UI库
          'vue-vendor': ['vue', 'vue-router', 'pinia'],       // Vue生态
          'utils': ['axios', 'dayjs', 'lodash-es']            // 工具库
        }
      }
    }
  },
  
  // ==================== CSS配置 ====================
  css: {
    preprocessorOptions: {
      scss: {
        // 全局SCSS变量和混入
        additionalData: `@import "@/styles/variables.scss";`
      }
    }
  }
})

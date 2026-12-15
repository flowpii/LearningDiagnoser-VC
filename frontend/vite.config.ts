// 复用课件 09 章前端架构：Vue3 + Vite 5，开发服务器 :3000，/api 代理到后端 :8000
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig({
  plugins: [vue()],
  server: {
    port: 3000,
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      },
    },
  },
  build: {
    rollupOptions: {
      output: {
        // 主 chunk 拆分：Element Plus / Vue 运行时各成独立 chunk，避免单包过大
        manualChunks(id) {
          if (!id.includes('node_modules')) return undefined
          if (id.includes('element-plus')) return 'vendor-element-plus'
          if (id.includes('/@vue/') || id.includes('/vue/') || id.includes('vue-router') || id.includes('pinia')) {
            return 'vendor-vue'
          }
          return 'vendor'
        },
      },
    },
  },
})

import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig({
  plugins: [vue()],
  server: {
    port: 5180,
    host: true, // 绑定 0.0.0.0，允许局域网访问
    // 编辑工具写文件时的临时目录会让 chokidar 崩掉（EBUSY），忽略掉
    watch: {
      ignored: ['**/.*.tmpdir/**', '**/node_modules/**'],
    },
  },
})
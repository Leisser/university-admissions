import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import { resolve } from 'path'

export default defineConfig({
  plugins: [vue()],
  resolve: {
    alias: {
      '@': resolve(__dirname, 'src')
    }
  },
  server: {
    port: 3001,
    host: '0.0.0.0',
    allowedHosts: [
      'admin.campusize.com',
      'admissions-admin.cloudandpillar.tech',
      'admissions-api.cloudandpillar.tech',
      'admissions-db.cloudandpillar.tech',
      'api.campusize.com',
      'dashboard',
      'localhost',
      '127.0.0.1',
      '159.89.147.185'
    ],
    proxy: {
      '/api': {
        target: process.env.VITE_API_URL?.replace('/api', '') || 'http://localhost:8000',
        changeOrigin: true
      }
    }
  }
})

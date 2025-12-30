import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import path from 'path'
import { fileURLToPath } from 'url'
import fs from 'fs'

const __dirname = path.dirname(fileURLToPath(import.meta.url))

// Check if running in Docker by looking for /.dockerenv file
const isDocker = fs.existsSync('/.dockerenv')

// Determine the API target
const apiTarget = isDocker ? 'http://web:8000' : 'http://localhost:8000'

console.log(`[Vite Config] Running in Docker: ${isDocker}`)
console.log(`[Vite Config] API Target: ${apiTarget}`)

export default defineConfig({
  plugins: [vue()],
  resolve: {
    alias: {
      '@': path.resolve(__dirname, './src'),
    },
  },
  server: {
    port: 5174,
    host: '0.0.0.0',
    allowedHosts: [
      'faculty.campusize.com',
      'api.campusize.com',
      'localhost',
      '127.0.0.1',
      '159.89.147.185'
    ],
    proxy: {
      '/api': {
        target: apiTarget,
        changeOrigin: true,
      },
      '/graphql': {
        target: apiTarget,
        changeOrigin: true,
      },
    },
  },
  build: {
    outDir: '../static/facultyportal',
    emptyOutDir: true,
  },
})


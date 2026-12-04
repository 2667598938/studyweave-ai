import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

// AUTH-A0: loopback only. /actuator is proxied to the local Core so the
// shell can show the real Core health; nothing else is proxied.
export default defineConfig({
  plugins: [vue()],
  server: {
    host: '127.0.0.1',
    port: 5173,
    proxy: {
      '/actuator': 'http://127.0.0.1:8080'
    }
  },
  preview: {
    host: '127.0.0.1',
    port: 4173,
    proxy: {
      '/actuator': 'http://127.0.0.1:8080'
    }
  }
})

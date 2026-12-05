import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

// Loopback only. The browser calls the Core through the same origin, so the
// HttpOnly session cookie and the CSRF token work without CORS.
//
// Only concrete API paths are proxied: the SPA has a page route at /auth and
// /plan, and proxying those prefixes would answer a page navigation with the
// Core's 404 JSON instead of the app shell.
const core = 'http://127.0.0.1:8080'
const proxy = Object.fromEntries(
  [
    '/actuator',
    '/auth/bootstrap',
    '/auth/email',
    '/auth/register',
    '/auth/login',
    '/auth/session',
    '/auth/logout',
    '/auth/receipts',
    '/auth/dev',
    '/plan/overview',
    '/plan/reporting-timezone',
    '/plan/goals',
    '/plan/tasks',
    '/plan/capacity',
  ].map((path) => [path, { target: core, changeOrigin: false }]),
)

export default defineConfig({
  plugins: [vue()],
  server: {
    host: '127.0.0.1',
    port: 5173,
    strictPort: true,
    proxy,
  },
  preview: {
    host: '127.0.0.1',
    port: 4173,
    strictPort: true,
    proxy,
  },
})

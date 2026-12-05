import { createRouter, createWebHistory } from 'vue-router'
import { useSessionStore } from './stores/session'
import { pendingAuth } from './api/auth-receipt'

/**
 * Routes.
 *
 * `/auth` is the single entry for sign-in and sign-up: the email step decides
 * which one applies, exactly as the Core does (an unknown address resolves to
 * CONFIRM_CREATE_OR_BIND, a known one to LOGIN).
 */
const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/',
      name: 'home',
      component: () => import('./views/HomeView.vue'),
    },
    {
      path: '/auth',
      name: 'auth',
      component: () => import('./views/AuthView.vue'),
      meta: { guestOnly: true },
    },
    {
      path: '/plan',
      name: 'plan',
      component: () => import('./views/PlanView.vue'),
      meta: { requiresAuth: true },
    },
    {
      path: '/sessions',
      name: 'sessions',
      // No auth requirement: the replacement flow arrives here signed out, with
      // a limited-purpose intent that only this page can redeem.
      component: () => import('./views/SessionsView.vue'),
    },
    {
      path: '/settings',
      name: 'settings',
      component: () => import('./views/SettingsView.vue'),
      meta: { requiresAuth: true },
    },
    {
      path: '/:pathMatch(.*)*',
      name: 'not-found',
      component: () => import('./views/NotFoundView.vue'),
    },
  ],
  scrollBehavior: () => ({ top: 0 }),
})

router.beforeEach(async (to) => {
  const session = useSessionStore()
  if (session.deviceAction && (to.meta.requiresAuth || to.meta.guestOnly)) return { name: 'sessions' }
  // One real probe against /auth/session decides everything; a protected page is
  // never rendered on a guessed state.
  if (session.status === 'unknown') {
    await session.restore()
  }
  if (to.meta.requiresAuth && !session.authenticated) {
    return { name: 'auth', query: { next: to.fullPath } }
  }
  if (to.meta.guestOnly && session.authenticated && pendingAuth()?.command !== 'login') {
    return { name: 'home' }
  }
  return true
})

export default router

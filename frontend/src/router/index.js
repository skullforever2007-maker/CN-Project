import { createRouter, createWebHistory } from 'vue-router'
import { auth, loadUser } from '../auth'
import LoginView from '../views/LoginView.vue'
import RegisterView from '../views/RegisterView.vue'
import ChangePasswordView from '../views/ChangePasswordView.vue'
import JoinView from '../views/JoinView.vue'
import RecordsView from '../views/RecordsView.vue'

import MeetingView from '../views/MeetingView.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', redirect: '/records' },
    { path: '/login', component: LoginView },
    { path: '/register', component: RegisterView },
    { path: '/change-password', component: ChangePasswordView, meta: { requiresAuth: true } },
    { path: '/join', component: JoinView, meta: { requiresAuth: true } },
    { path: '/records', component: RecordsView, meta: { requiresAuth: true } },
    { path: '/meeting', name: 'meeting', component: MeetingView },
    
  ],
})

router.beforeEach(async (to) => {
  if (!auth.loaded) await loadUser()
  if (to.meta.requiresAuth && !auth.user) return '/login'
})

export default router


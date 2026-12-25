import { createRouter, createWebHistory } from 'vue-router'
import { auth, loadUser } from '../auth'
import LoginView from '../views/LoginView.vue'
import RegisterView from '../views/RegisterView.vue'
import ChangePasswordView from '../views/ChangePasswordView.vue'
import JoinView from '../views/JoinView.vue'
import RecordsView from '../views/RecordsView.vue'
import PlayerView from '../views/PlayerView.vue'
import TasksView from '../views/TasksView.vue'
import EmergencyView from '../views/EmergencyView.vue'
import GameMasterView from '../views/GameMasterView.vue'

import MeetingView from '../views/MeetingView.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', redirect: '/records' },
    { path: '/login', component: LoginView },
    { path: '/register', component: RegisterView },
    { path: '/change-password', component: ChangePasswordView, meta: { requiresAuth: true } },
    { path: '/join', component: JoinView, meta: { requiresAuth: true, noAdmin: true } },
    { path: '/records', component: RecordsView, meta: { requiresAuth: true } },
    { path: '/meeting', name: 'meeting', component: MeetingView, meta: { requiresAuth: true } },
    
    { path: '/player', component: PlayerView, meta: { requiresAuth: true, noAdmin: true } },
    { path: '/tasks', component: TasksView, meta: { requiresAuth: true, noAdmin: true } },
    { path: '/emergency', component: EmergencyView, meta: { requiresAuth: true, noAdmin: true } },
    { path: '/gm', component: GameMasterView, meta: { requiresAuth: true, requiresAdmin: true } },
  ],
})

router.beforeEach(async (to) => {
  if (!auth.loaded) await loadUser()
  if (to.meta.requiresAuth && !auth.user) return '/login'
  if (to.meta.requiresAdmin && auth.user?.role !== 'admin') return '/'
  if (to.meta.noAdmin && auth.user?.role === 'admin') return '/gm'
})

export default router


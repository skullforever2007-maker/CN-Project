<script setup>
import { auth, logout } from './auth'
import { useRouter } from 'vue-router'
const router = useRouter()
async function doLogout() { await logout(); router.push('/login') }
</script>

<template>
  <nav>
  <strong>🚀 Campus <span style="color:var(--red)">Sabotage</span></strong>
    <template v-if="auth.user">
      <RouterLink to="/records">Crew list</RouterLink>
      <RouterLink to="/join">Join lobby</RouterLink>
      <RouterLink to="/meeting">Meeting</RouterLink>
      <RouterLink to="/change-password">Change password</RouterLink>
      <button @click="doLogout">Logout ({{ auth.user.email }})</button>
    </template>
    <template v-else>
      <RouterLink to="/login">Login</RouterLink>
      <RouterLink to="/register">Register</RouterLink>
    </template>
  </nav>
  <main>
    <RouterView />
  </main>
</template>

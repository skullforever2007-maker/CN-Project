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
      <template v-if="auth.user.role === 'admin'">
        <RouterLink to="/gm">Game Master</RouterLink>
      </template>
      <template v-else>
        <RouterLink to="/join">Join lobby</RouterLink>
        <RouterLink to="/player">Player card</RouterLink>
        <RouterLink to="/tasks">Tasks</RouterLink>
        <RouterLink to="/emergency">🚨 Emergency</RouterLink>
      </template>
      <RouterLink to="/meeting">Voting</RouterLink>
      <RouterLink to="/change-password">Change password</RouterLink>
      <button class="logout" @click="doLogout">Logout ({{ auth.user.email }})</button>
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

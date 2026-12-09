<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { api, errorText } from '../api'
import { loadUser } from '../auth'
const taglines = [
  'Sus activity detected. Please log in.',
  'Trust no one. Not even the login form.',
  'Complete your tasks. Avoid the impostor.',
  'Emergency meeting? Log in first.',
]
const tagline = taglines[Math.floor(Math.random() * taglines.length)]
const router = useRouter()
const email = ref('')
const password = ref('')
const message = ref('')

async function submit() {
  message.value = ''
  try {
    await api('/auth/login', { method: 'POST', body: { email: email.value, password: password.value } })
    await loadUser()
    router.push('/records')
  } catch (e) { message.value = errorText(e) }
}
</script>
<template>
  <div class="card">
    <div class="float">👨‍🚀</div>
    <h2>Crew Login</h2>
    <p class="tagline">{{ tagline }}</p>
    <form @submit.prevent="submit">
      <input v-model="email" type="email" placeholder="Email" required />
      <input v-model="password" type="password" maxlength="72" placeholder="Password" required />
      <button>Log in</button>
    </form>
    <p v-if="message" class="error">{{ message }}</p>
  </div>
</template>

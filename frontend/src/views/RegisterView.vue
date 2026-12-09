<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { api, errorText } from '../api'

const router = useRouter()
const email = ref('')
const password = ref('')
const message = ref('')

async function submit() {
  message.value = ''
  try {
    await api('/auth/register', { method: 'POST', body: { email: email.value, password: password.value } })
    router.push('/login')
  } catch (e) { message.value = errorText(e) }
}
</script>

<template>
  <div class="card">
    <h2>Join the crew</h2>
    <p class="tagline">Pick a name. Hide your secrets.</p>
    <form @submit.prevent="submit">
      <input v-model="email" type="email" placeholder="Email" required />
      <input v-model="password" type="password" minlength="8" maxlength="72" placeholder="Password (8+ characters)" required />
      <button>Register</button>
    </form>
    <p v-if="message" class="error">{{ message }}</p>
  </div>
</template>

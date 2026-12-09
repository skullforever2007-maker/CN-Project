<script setup>
import { ref } from 'vue'
import { api, errorText } from '../api'

const oldPassword = ref('')
const newPassword = ref('')
const message = ref('')
const ok = ref(false)

async function submit() {
  message.value = ''; ok.value = false
  try {
    await api('/auth/password', { method: 'PUT',
      body: { old_password: oldPassword.value, new_password: newPassword.value } })
    ok.value = true
    message.value = 'Password changed.'
    oldPassword.value = ''; newPassword.value = ''
  } catch (e) { message.value = errorText(e) }
}
</script>

<template>
  <div class="card">
    <h2>Change password</h2>
    <form @submit.prevent="submit">
      <input v-model="oldPassword" type="password" maxlength="72" placeholder="Old password" required />
      <input v-model="newPassword" type="password" minlength="8" placeholder="New password (8+ characters)" required />
      <button>Change</button>
    </form>
    <p v-if="message" :class="ok ? 'badge-lab' : 'error'">{{ message }}</p>
  </div>
</template>

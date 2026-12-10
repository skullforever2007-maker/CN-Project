<script setup>
import { ref, onMounted } from 'vue'
import { api, errorText } from '../api'
import { auth } from '../auth'

const nickname = ref('')
const phone = ref('')
const labSeat = ref('')
const hasCard = ref(false)
const message = ref('')
const ok = ref(false)
const loading = ref(true)

function fill(r) {
  nickname.value = r.nickname
  phone.value = r.phone
  labSeat.value = r.lab_seat
  hasCard.value = true
}

onMounted(async () => {
  try {
    const list = await api('/records')
    if (auth.user && auth.user.role !== 'admin' && list.length > 0) fill(list[0])
  } catch (e) {
    message.value = errorText(e)
  }
  loading.value = false
})

async function submit() {
  message.value = ''
  ok.value = false
  const body = {
    nickname: nickname.value.trim(),
    phone: phone.value.trim(),
    lab_seat: labSeat.value.trim(),
  }
  try {
    if (hasCard.value) {
      await api('/records/me', { method: 'PUT', body })
    } else {
      try {
        await api('/records', { method: 'POST', body })
      } catch (e) {
        const already = e.status === 400 && typeof e.error === 'string' && e.error.includes('already have')
        if (!already) throw e
        await api('/records/me', { method: 'PUT', body })
      }
    }
    hasCard.value = true
    ok.value = true
    message.value = 'Crew card saved.'
  } catch (e) {
    message.value = errorText(e)
  }
}
</script>

<template>
  <div class="card">
    <h2>{{ hasCard ? 'Update your crew card' : 'Join the crew' }}</h2>
    <p v-if="loading">Loading...</p>
    <form v-else @submit.prevent="submit">
      <input v-model="nickname" maxlength="30" placeholder="Nickname (max 30)" required />
      <input v-model="phone" pattern="^\+?\d{10,15}$" title="10 to 15 digits, optional leading +"
             placeholder="Phone, e.g. +923001234567" required />
      <input v-model="labSeat" maxlength="20" placeholder="Lab seat (max 20)" required />
      <button>{{ hasCard ? 'Update card' : 'Save card' }}</button>
    </form>
    <p v-if="message" :class="ok ? 'badge-lab' : 'error'">{{ message }}</p>
  </div>
</template>

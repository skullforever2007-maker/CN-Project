<script setup>
import { ref, computed, onMounted } from 'vue'
import { api, errorText } from '../api'
import { auth } from '../auth'

const records = ref([])
const message = ref('')
const loading = ref(true)
const isAdmin = computed(() => auth.user && auth.user.role === 'admin')

async function load() {
  try {
    records.value = await api('/records')
  } catch (e) {
    message.value = errorText(e)
  }
  loading.value = false
}

async function remove(r) {
  if (!window.confirm('Delete the card of ' + r.nickname + '?')) return
  message.value = ''
  try {
    await api('/records/' + r.id, { method: 'DELETE' })
    await load()
  } catch (e) {
    message.value = errorText(e)
  }
}

onMounted(load)
</script>

<template>
  <div class="card">
    <h2>Crew records</h2>
    <p v-if="loading">Loading...</p>
    <p v-else-if="records.length === 0">No crew cards yet. Open "Join lobby" to add yours.</p>
    <table v-else class="records">
      <thead>
        <tr>
          <th>Nickname</th><th>Phone</th><th>Seat</th><th v-if="isAdmin"></th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="r in records" :key="r.id">
          <td>{{ r.nickname }}</td>
          <td>{{ r.phone }}</td>
          <td>{{ r.lab_seat }}</td>
          <td v-if="isAdmin"><button class="danger" @click="remove(r)">Delete</button></td>
        </tr>
      </tbody>
    </table>
    <p v-if="message" class="error">{{ message }}</p>
  </div>
</template>

<style scoped>
.records { width: 100%; border-collapse: collapse; }
.records th, .records td { text-align: left; padding: 8px; border-bottom: 1px solid #6b7390; }
.records th { color: #38fedc; }
.danger { background: #ff3b3b; color: #fff; }
</style>

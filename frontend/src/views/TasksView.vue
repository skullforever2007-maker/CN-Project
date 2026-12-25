<script setup>
import { ref, onMounted } from 'vue'
import { api, errorText } from '../api'

const tasks = ref([])
const message = ref('')

async function load() {
  try { tasks.value = await api('/tasks') } catch (e) { message.value = errorText(e) }
}
async function finish(t) {
  message.value = ''
  try { await api(`/tasks/${t.id}/done`, { method: 'POST' }); await load() }
  catch (e) { message.value = errorText(e) }
}
onMounted(load)
</script>

<template>
  <div class="card">
    <h2>✅ My tasks</h2>
    <p v-if="message" class="error">{{ message }}</p>
    <p v-if="!tasks.length && !message">No tasks yet. Wait for the Game Master.</p>
    <div v-for="t in tasks" :key="t.id" class="row">
      <span :class="{ done: t.done }">{{ t.done ? '✅' : '⬜' }} {{ t.title }}</span>
      <button v-if="!t.done" @click="finish(t)">Mark done</button>
    </div>
  </div>
</template>

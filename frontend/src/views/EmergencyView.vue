<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { api, errorText } from '../api'

const net = ref(null)
const events = ref([])
const message = ref('')
const ok = ref(false)
let timer = null

async function loadEvents() {
  try { events.value = await api('/events') } catch { /* ignore one failed refresh */ }
}

onMounted(async () => {
  try { net.value = await api('/whoami') } catch (e) { message.value = errorText(e) }
  await loadEvents()
  timer = setInterval(loadEvents, 5000)        // refresh every 5 seconds
})
onUnmounted(() => clearInterval(timer))

async function call() {
  message.value = ''; ok.value = false
  try {
    const r = await api('/meeting', { method: 'POST' })
    ok.value = true; message.value = r.message
    await loadEvents()
  } catch (e) { message.value = errorText(e) }  // 403 shows the server's reason below
}
</script>

<template>
  <div class="stack">
    <div class="card">
      <h2>🚨 Emergency meeting</h2>
      <button class="emergency" :disabled="!net || !net.in_lab" @click="call">Call meeting</button>
      <p v-if="net && !net.in_lab" class="badge-ghost">You are a ghost. Go to the lab to call a meeting.</p>
      <p v-if="message" :class="ok ? 'badge-lab' : 'error'">{{ message }}</p>
    </div>

    <div class="card">
      <h2>📣 Latest news</h2>
      <p v-if="!events.length">Nothing yet.</p>
      <div v-for="e in events" :key="e.id" class="event" :class="e.kind">
        {{ e.message }}
      </div>
    </div>
  </div>
</template>

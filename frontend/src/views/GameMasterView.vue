<script setup>
import { ref, onMounted } from 'vue'
import { api, errorText } from '../api'

const users = ref([])
const cards = ref([])
const message = ref('')
const ok = ref(false)

const taskTitle = ref('')
const taskUser = ref('')
const sabotageText = ref('')

function say(text, good = true) { message.value = text; ok.value = good }

async function load() {
  try {
    users.value = await api('/admin/users')
    cards.value = await api('/records')
  } catch (e) { say(errorText(e), false) }
}
onMounted(load)

async function startRound() {
  try {
    const r = await api('/admin/assign-roles', { method: 'POST' })
    say(`Round started: ${r.players} players, ${r.impostors} impostor(s).`)
    await load()
  } catch (e) { say(e.status === 400 ? String(e.error) : errorText(e), false) }
}
async function eliminate(c) {
  try { await api(`/admin/eliminate/${c.id}`, { method: 'POST' }); say(`${c.nickname} eliminated.`); await load() }
  catch (e) { say(errorText(e), false) }
}
async function createTask() {
  try {
    await api('/admin/tasks', { method: 'POST',
      body: { title: taskTitle.value, user_id: Number(taskUser.value) } })
    say('Task created.'); taskTitle.value = ''
  } catch (e) { say(errorText(e), false) }
}
async function sabotage() {
  try {
    await api('/admin/sabotage', { method: 'POST', body: { message: sabotageText.value } })
    say('Sabotage sent!'); sabotageText.value = ''
  } catch (e) { say(errorText(e), false) }
}
</script>

<template>
  <div class="stack">
    <p v-if="message" :class="ok ? 'badge-lab' : 'error'">{{ message }}</p>

    <div class="card">
      <h2>🎮 Game Master</h2>
      <button @click="startRound">Start round and assign roles</button>
      <p><small>Roles are assigned at random and stored encrypted. Everyone is revived.</small></p>
    </div>

    <div class="grid2">
      <div class="card">
        <h3>Players</h3>
        <p v-if="!cards.length">No player cards yet.</p>
        <div v-for="c in cards" :key="c.id" class="row">
          <span :class="{ 'badge-ghost': !c.is_alive }">
            {{ c.nickname }} · {{ c.game_role || 'no role' }} {{ c.is_alive ? '' : '👻' }}
          </span>
          <button v-if="c.is_alive" class="danger" @click="eliminate(c)">Eliminate</button>
          <button v-else @click="revive(c)">Revive</button>
        </div>
      </div>

      <div class="col">
        <div class="card">
          <h3>Create task</h3>
          <form @submit.prevent="createTask">
            <input v-model="taskTitle" maxlength="100" placeholder="Task (e.g. Wipe the whiteboard)" required />
            <select v-model="taskUser" required>
              <option disabled value="">Assign to...</option>
              <option v-for="u in users.filter(u => u.role !== 'admin')" :key="u.id" :value="u.id">{{ u.email }}</option>
            </select>
            <button>Create</button>
          </form>
        </div>
        <div class="card">
          <h3>Sabotage</h3>
          <form @submit.prevent="sabotage">
            <input v-model="sabotageText" maxlength="100" placeholder="Lights are out!" required />
            <button class="danger">Trigger sabotage</button>
          </form>
        </div>
      </div>
    </div>
  </div>
</template>

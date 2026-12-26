<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { api } from '../api'

const s = ref(null), pick = ref(null), error = ref('')
let timer
async function load() {
  try { s.value = await api('/meeting/state') } catch (e) { error.value = e.message }
}
async function send(path, body) {
  error.value = ''
  try { await api(path, { method: 'POST', body }); pick.value = null } catch (e) { error.value = e.message }
  await load()
}
const canVote = () => s.value.me?.alive && !s.value.meeting.voted.includes(s.value.me.id)
onMounted(() => { load(); timer = setInterval(load, 2000) })
onUnmounted(() => clearInterval(timer))
</script>

<template>
  <div class="stack" v-if="s">
    <p v-if="error" class="error">{{ error }}</p>
    <div class="card" v-if="s.winner">
      <h2>{{ s.winner === 'impostors' ? '🔪 Impostors win' : '🛠️ Crewmates win' }}</h2>
      <p v-for="p in s.players" :key="p.id">{{ p.nickname }}: {{ p.role }}</p>
    </div>
    <div class="card" v-else>
      <h2>🚨 {{ s.meeting ? `Who is the impostor? ${s.meeting.seconds_left}s` : 'Emergency' }}</h2>
      <p v-if="!s.me">Waiting for the Game Master to start a round with you in it.</p>
      <p v-else-if="!s.me.alive" class="badge-ghost">👻 You are a ghost. You can watch and finish tasks.</p>

      <template v-if="!s.meeting">
        <p v-if="s.last_result">{{ s.last_result }}</p>
        <button v-if="s.me?.alive" class="emergency" :disabled="!s.in_lab" @click="send('/meeting/call')">Call meeting or report body</button>
        <p v-if="s.me?.alive && !s.in_lab">Go to the lab to call a meeting.</p>
      </template>

      <div v-for="p in s.players" :key="p.id" class="row">
        <span :class="{ 'badge-ghost': !p.alive || (!s.meeting && !s.me) }">
          {{ p.alive ? '👨‍🚀' : '👻' }} {{ p.nickname }} <small>seat {{ p.seat }}</small>
          <b v-if="s.meeting?.voted.includes(p.id)" class="badge-lab"> ✓ voted</b>
        </span>
        <button v-if="s.meeting && p.alive && canVote()" :class="{ danger: pick === p.id }" @click="pick = p.id">
          {{ pick === p.id ? 'Selected' : 'Select' }}
        </button>
        <button v-else-if="!s.meeting && s.me?.role === 'impostor' && s.me.alive && p.alive && p.id !== s.me.id"
                class="danger" @click="send('/meeting/kill/' + p.id)">Kill</button>
      </div>

      <div class="row" v-if="s.meeting && canVote()">
        <button :disabled="pick === null" @click="send('/meeting/vote', { target_id: pick })">Vote</button>
        <button @click="send('/meeting/vote', { target_id: null })">Skip vote</button>
      </div>
      <p v-else-if="s.meeting && s.me?.alive">Vote locked in. Waiting for the others.</p>
    </div>
  </div>
</template>

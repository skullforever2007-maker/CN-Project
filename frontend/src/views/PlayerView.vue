<script setup>
import { ref, onMounted } from 'vue'
import { api, errorText } from '../api'
import { auth } from '../auth'

const me = ref(null)
const net = ref(null)
const message = ref('')

onMounted(async () => {
  try {
    net.value = await api('/whoami')
    if (auth.user?.role !== 'admin') {          // a Game Master has no player card
      const rows = await api('/records')
      me.value = rows.length ? rows[0] : null
    }
  } catch (e) { message.value = errorText(e) }
})
</script>

<template>
  <div class="stack">
    <p v-if="message" class="error">{{ message }}</p>
    <div class="grid2" v-if="me">
      <div class="card">
        <h2>👨‍🚀 {{ me.nickname }}</h2>
        <p v-if="net">
          <span v-if="net.in_lab" class="badge-lab">● In the lab</span>
          <span v-else class="badge-ghost">👻 Ghost (not in the lab)</span>
        </p>
        <p>Seat: <b>{{ me.lab_seat }}</b></p>
        <p>Status:
          <span v-if="me.is_alive" class="badge-lab">Alive</span>
          <span v-else class="badge-ghost">👻 Eliminated</span>
        </p>
      </div>
      <div class="card secret">
        <small>Only you can see this</small>
        <div v-if="me.game_role" class="big-role"
             :style="{ color: me.game_role === 'impostor' ? 'var(--red)' : 'var(--cyan)' }">
          {{ me.game_role === 'impostor' ? '🔪 Impostor' : '🛠️ Crewmate' }}
        </div>
        <p v-else>No role yet. Wait for the Game Master to start a round.</p>
      </div>
    </div>
    <div class="card" v-else-if="!message">
      <h2>👨‍🚀 Player card</h2>
      <p>No card yet. Go to Join lobby first.</p>
    </div>
  </div>
</template>

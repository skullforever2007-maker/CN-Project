<template>
  <div class="meeting-container">
    <!-- 1. NO ACTIVE MEETING: EMERGENCY BUTTON -->
    <div v-if="!meeting || meeting.status === 'closed'" class="card emergency-hub">
      <h2>Emergency Hub</h2>

      <!-- Show previous meeting result if one just finished -->
      <div v-if="meeting && meeting.status === 'closed'" class="result-banner">
        <h3>Meeting Concluded</h3>
        <p class="outcome-text">{{ meeting.outcome_summary }}</p>
        <ul v-if="meeting.tally && meeting.tally.length" class="tally-list">
          <li v-for="item in meeting.tally" :key="item.nickname">
            <span>{{ item.nickname }}</span>
            <strong>{{ item.votes }} vote(s)</strong>
          </li>
        </ul>
      </div>

      <button
        class="emergency-btn"
        :disabled="!currentPlayer || !currentPlayer.is_alive || loading"
        @click="triggerMeeting"
      >
        🚨 CALL EMERGENCY MEETING
      </button>
      <p v-if="currentPlayer && !currentPlayer.is_alive" class="dead-notice">
        You have been eliminated and cannot call meetings or vote.
      </p>
    </div>

    <!-- 2. ACTIVE VOTING SESSION -->
    <div v-else class="card voting-board">
      <div class="board-header">
        <h2>🚨 {{ meeting.reason }}</h2>
        <span class="progress-pill">
          {{ meeting.votes_cast }} of {{ meeting.total_living }} voted
        </span>
      </div>

      <div class="player-grid">
        <div
          v-for="player in players"
          :key="player.id"
          class="player-card"
          :class="{
            eliminated: !player.is_alive,
            selected: selectedTargetId === player.id,
            voted: meeting.voted_player_ids.includes(player.id)
          }"
          @click="selectSuspect(player)"
        >
          <div class="player-info">
            <span class="player-nickname">{{ player.nickname }}</span>
            <span v-if="!player.is_alive" class="badge dead">Eliminated</span>
            <span v-else-if="meeting.voted_player_ids.includes(player.id)" class="badge voted-badge">
              ✓ Voted
            </span>
          </div>
        </div>
      </div>

      <!-- Voting Controls -->
      <div v-if="canVote" class="vote-actions">
        <button
          class="btn-confirm"
          :disabled="selectedTargetId === undefined || loading"
          @click="submitVote(selectedTargetId)"
        >
          Confirm Vote
        </button>
        <button
          class="btn-skip"
          :disabled="loading"
          @click="submitVote(null)"
        >
          Skip Vote
        </button>
      </div>

      <div v-else class="waiting-banner">
        <p v-if="hasVoted">✓ Your vote is locked in. Waiting for remaining players...</p>
        <p v-else>Spectating (Eliminated players cannot vote).</p>
      </div>

      <!-- Game Master Override -->
      <div class="gm-controls">
        <button class="btn-gm" @click="forceClose">
          End Voting Now (Game Master)
        </button>
      </div>
    </div>

    <p v-if="errorMsg" class="error-text">{{ errorMsg }}</p>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'

// Replace with however your app stores the logged-in player's ID (e.g., localStorage or Pinia)
const currentPlayerId = ref(Number(localStorage.getItem('player_id')) || 1)

const meeting = ref(null)
const players = ref([])
const selectedTargetId = ref(undefined)
const loading = ref(false)
const errorMsg = ref('')
let pollTimer = null

const currentPlayer = computed(() =>
  players.value.find((p) => p.id === currentPlayerId.value)
)

const hasVoted = computed(() =>
  meeting.value?.voted_player_ids?.includes(currentPlayerId.value)
)

const canVote = computed(() =>
  meeting.value?.status === 'active' &&
  currentPlayer.value?.is_alive &&
  !hasVoted.value
)

async function fetchStatus() {
  try {
    const res = await fetch('/api/v1/meeting/active')
    const json = await res.json()
    if (json.success) {
      meeting.value = json.data.meeting
      players.value = json.data.players || []
    }
  } catch (err) {
    console.error('Polling error:', err)
  }
}

async function triggerMeeting() {
  loading.value = true
  errorMsg.value = ''
  try {
    const res = await fetch('/api/v1/meeting/call', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        caller_id: currentPlayerId.value,
        reason: 'Emergency Meeting'
      })
    })
    const json = await res.json()
    if (!res.ok) throw new Error(json.detail || 'Could not call meeting')
    selectedTargetId.value = undefined
    await fetchStatus()
  } catch (err) {
    errorMsg.value = err.message
  } finally {
    loading.value = false
  }
}

function selectSuspect(player) {
  if (!canVote.value || !player.is_alive) return
  selectedTargetId.value = player.id
}

async function submitVote(targetId) {
  if (!meeting.value) return
  loading.value = true
  errorMsg.value = ''
  try {
    const res = await fetch(`/api/v1/meeting/${meeting.value.id}/vote`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        voter_id: currentPlayerId.value,
        target_id: targetId
      })
    })
    const json = await res.json()
    if (!res.ok) throw new Error(json.detail || 'Vote failed')
    await fetchStatus()
  } catch (err) {
    errorMsg.value = err.message
  } finally {
    loading.value = false
  }
}

async function forceClose() {
  if (!meeting.value) return
  await fetch(`/api/v1/meeting/${meeting.value.id}/force-close`, { method: 'POST' })
  await fetchStatus()
}

onMounted(() => {
  fetchStatus()
  pollTimer = setInterval(fetchStatus, 2500)
})

onUnmounted(() => {
  if (pollTimer) clearInterval(pollTimer)
})
</script>

<style scoped>
.meeting-container { max-width: 680px; margin: 2rem auto; padding: 1rem; font-family: sans-serif; }
.card { background: #1e1e2e; color: #fff; padding: 1.5rem; border-radius: 12px; }
.emergency-hub { text-align: center; }
.emergency-btn {
  background: linear-gradient(135deg, #e63946, #f4a261);
  color: #fff; font-size: 1.25rem; font-weight: bold;
  padding: 1.2rem 2.2rem; border: none; border-radius: 50px;
  cursor: pointer; margin-top: 1rem; box-shadow: 0 4px 15px rgba(230, 57, 70, 0.4);
}
.emergency-btn:disabled { opacity: 0.4; cursor: not-allowed; }
.board-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem; }
.progress-pill { background: #2b2d42; padding: 0.4rem 0.9rem; border-radius: 20px; font-weight: bold; }
.player-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(180px, 1fr)); gap: 0.8rem; }
.player-card {
  background: #2b2d42; padding: 1rem; border-radius: 8px;
  border: 2px solid transparent; cursor: pointer; transition: 0.15s;
}
.player-card.selected { border-color: #f4a261; background: #3a3d5c; }
.player-card.eliminated { opacity: 0.45; cursor: not-allowed; text-decoration: line-through; }
.badge { display: inline-block; font-size: 0.75rem; padding: 0.2rem 0.5rem; border-radius: 4px; margin-left: 0.5rem; }
.badge.dead { background: #e63946; }
.badge.voted-badge { background: #2a9d8f; }
.vote-actions { display: flex; gap: 1rem; margin-top: 1.5rem; }
.btn-confirm { flex: 1; background: #2a9d8f; color: white; border: none; padding: 0.8rem; border-radius: 8px; font-weight: bold; cursor: pointer; }
.btn-confirm:disabled { opacity: 0.4; cursor: not-allowed; }
.btn-skip { background: #6c757d; color: white; border: none; padding: 0.8rem 1.2rem; border-radius: 8px; cursor: pointer; }
.result-banner { background: #2b2d42; padding: 1rem; border-radius: 8px; margin-bottom: 1.5rem; }
.outcome-text { font-size: 1.2rem; font-weight: bold; color: #f4a261; }
.tally-list { list-style: none; padding: 0; margin-top: 0.8rem; }
.tally-list li { display: flex; justify-content: space-between; padding: 0.3rem 0; border-bottom: 1px solid #3f425e; }
.gm-controls { margin-top: 1.5rem; text-align: right; }
.btn-gm { background: transparent; color: #adb5bd; border: 1px solid #495057; padding: 0.4rem 0.8rem; border-radius: 6px; cursor: pointer; font-size: 0.8rem; }
.error-text { color: #ff6b6b; margin-top: 1rem; text-align: center; }
</style>
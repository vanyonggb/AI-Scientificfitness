<template>
  <view class="page-wrap">
    <!-- Top Live Stats Bar -->
    <view class="card stats-bar">
      <view class="stat-col">
        <text class="stat-val">{{ formattedElapsed }}</text>
        <text class="sub-text">训练时长</text>
      </view>
      <view class="stat-col">
        <text class="stat-val">{{ totalVolume }} kg</text>
        <text class="sub-text">累计容量</text>
      </view>
      <view class="stat-col">
        <text class="stat-val pr-val">{{ prCount }}</text>
        <text class="sub-text">PR 突破</text>
      </view>
    </view>

    <!-- Active Workout Music Playlist Strip (Direct Play/Pause/Next) -->
    <view class="card music-strip">
      <view style="flex: 1;" @click="openPlaylists">
        <view class="music-title">
          🎵 {{ player.currentTrack ? player.currentTrack.title : (activePlaylist?.title || '绑定你的训练战歌') }}
        </view>
        <view class="sub-text">
          {{ player.isPlaying ? '正在播放 · 点击歌名切歌单' : (activePlaylist ? `${activePlaylist.bpm_tag} · 点右侧立即开播` : '点击上传本地 MP3 歌单') }}
        </view>
      </view>
      <view style="display: flex; gap: 10rpx; align-items: center;">
        <view class="badge" @click="toggleWorkoutMusic">{{ player.isPlaying ? '⏸ 暂停' : '▶ 播放' }}</view>
        <view v-if="player.currentTrack" class="badge" @click="player.next()">⏭</view>
      </view>
    </view>

    <!-- Exercise Cards -->
    <view v-for="(ex, exIdx) in workoutExercises" :key="ex.exercise_id" class="card">
      <view class="row-between">
        <view>
          <text class="card-title" style="margin-bottom: 4rpx;">{{ exIdx + 1 }}. {{ ex.name }}</text>
          <view class="sub-text">
            目标 {{ ex.target_sets }} 组 × {{ ex.target_reps }} 次 · RPE {{ ex.target_rpe }}
            <text v-if="ex.lastBest1rm > 0"> · 历史最佳 1RM: {{ ex.lastBest1rm }}kg</text>
          </view>
        </view>
      </view>

      <view class="set-header">
        <text class="col-set">组</text>
        <text class="col-prev">上次成绩</text>
        <text class="col-inp">重量(kg)</text>
        <text class="col-inp">次数</text>
        <text class="col-rpe">RPE</text>
        <text class="col-act">完成</text>
      </view>

      <view
        v-for="(s, sIdx) in ex.sets"
        :key="sIdx"
        :class="['set-row', s.done ? 'set-done' : '']"
      >
        <text class="col-set">{{ sIdx + 1 }}</text>
        <text class="col-prev sub-text">{{ s.prevText }}</text>
        <input v-model.number="s.weight_kg" type="digit" class="col-inp num-input" />
        <input v-model.number="s.reps" type="number" class="col-inp num-input" />
        <input v-model.number="s.rpe" type="digit" class="col-rpe num-input" />
        <view
          :class="['check-btn', s.done ? 'checked' : '']"
          @click="completeSet(ex, s, sIdx + 1)"
        >
          {{ s.done ? '✓' : '○' }}
        </view>
      </view>

      <view class="add-set-btn" @click="addSet(ex)">+ 增加一组</view>
    </view>

    <!-- Finish Workout Button -->
    <view class="btn-primary" style="margin-top: 24rpx;" @click="finishWorkout">
      完成并结算本次训练
    </view>

    <!-- Floating Rest Timer -->
    <view v-if="restSecondsLeft > 0" class="rest-bar">
      <view>
        <text class="sub-text">组间休息倒计时</text>
        <view class="rest-time">{{ restSecondsLeft }}s</view>
      </view>
      <view class="rest-actions">
        <view class="rest-pill" @click="adjustRest(-15)">-15s</view>
        <view class="rest-pill" @click="adjustRest(15)">+15s</view>
        <view class="rest-pill skip" @click="restSecondsLeft = 0">跳过</view>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { computed, onUnmounted, ref } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { api } from '@/api/client'
import { useFitnessStore } from '@/stores/fitness'
import { usePlayerStore } from '@/stores/player'

const store = useFitnessStore()
const player = usePlayerStore()
const sessionId = ref<number | null>(null)
const elapsedSeconds = ref(0)
const restSecondsLeft = ref(0)
const prCount = ref(0)
const workoutExercises = ref<any[]>([])
const activePlaylist = ref<any>(null)

let mainTimer: ReturnType<typeof setInterval> | null = null

const formattedElapsed = computed(() => {
  const m = String(Math.floor(elapsedSeconds.value / 60)).padStart(2, '0')
  const s = String(elapsedSeconds.value % 60).padStart(2, '0')
  return `${m}:${s}`
})

const totalVolume = computed(() => {
  let vol = 0
  for (const ex of workoutExercises.value) {
    for (const s of ex.sets) {
      if (s.done) vol += (Number(s.weight_kg) || 0) * (Number(s.reps) || 0)
    }
  }
  return Math.round(vol)
})

onLoad(async () => {
  api.listPlaylists().then((pls: any[]) => {
    activePlaylist.value = pls.find((p) => p.is_default) || pls[0] || null
  }).catch(() => {})
  const activeDay = store.activeDayForWorkout
  if (!activeDay) {
    uni.showToast({ title: '未选择训练日', icon: 'none' })
    return
  }

  // Start backend session (graceful offline fallback)
  try {
    const sess = await api.startSession({
      plan_day_id: activeDay.dayId,
      title: activeDay.title,
    })
    sessionId.value = sess.id
  } catch {
    sessionId.value = null
  }

  // Load previous performance for progressive overload
  const enriched = []
  for (const ex of activeDay.exercises) {
    let prevSets: any[] = []
    let best1rm = 0
    try {
      const hist = await api.getLastPerformance(ex.exercise_id)
      prevSets = hist.sets || []
      best1rm = hist.best_1rm || 0
    } catch {
      // ignore offline
    }

    const sets = Array.from({ length: ex.target_sets }, (_, idx) => {
      const prev = prevSets[idx]
      return {
        weight_kg: prev ? prev.weight_kg : 20,
        reps: prev ? prev.reps : 10,
        rpe: ex.target_rpe || 8,
        prevText: prev ? `${prev.weight_kg}×${prev.reps}` : '首次',
        done: false,
      }
    })

    enriched.push({ ...ex, lastBest1rm: best1rm, sets })
  }
  workoutExercises.value = enriched

  mainTimer = setInterval(() => {
    elapsedSeconds.value += 1
    if (restSecondsLeft.value > 0) {
      restSecondsLeft.value -= 1
      if (restSecondsLeft.value === 0) {
        uni.vibrateShort({})
      }
    }
  }, 1000)
})

onUnmounted(() => {
  if (mainTimer) clearInterval(mainTimer)
})

async function completeSet(ex: any, setRow: any, setOrder: number) {
  if (setRow.done) {
    setRow.done = false
    return
  }
  setRow.done = true
  restSecondsLeft.value = ex.rest_seconds || 90

  // Persist locally for offline resilience
  uni.setStorageSync('scifit_active_workout_backup', workoutExercises.value)

  if (sessionId.value) {
    try {
      const logged = await api.logSet(sessionId.value, {
        exercise_id: ex.exercise_id,
        set_order: setOrder,
        set_type: 'working',
        weight_kg: Number(setRow.weight_kg) || 0,
        reps: Number(setRow.reps) || 1,
        rpe: Number(setRow.rpe) || 8,
      })
      if (logged.is_pr) {
        prCount.value += 1
        uni.showToast({ title: `🎉 NEW PR! 估算1RM ${logged.estimated_1rm}kg`, icon: 'none' })
      }
    } catch {
      // queued in local backup
    }
  }
}

function addSet(ex: any) {
  const last = ex.sets[ex.sets.length - 1]
  ex.sets.push({
    weight_kg: last ? last.weight_kg : 20,
    reps: last ? last.reps : 10,
    rpe: 8,
    prevText: '加组',
    done: false,
  })
}

function adjustRest(delta: number) {
  restSecondsLeft.value = Math.max(0, restSecondsLeft.value + delta)
}

function openPlaylists() {
  uni.navigateTo({ url: '/pages/playlists/index' })
}

function toggleWorkoutMusic() {
  if (player.currentTrack) {
    player.togglePlay()
  } else if (activePlaylist.value) {
    player.playPlaylist(activePlaylist.value, 0)
  } else {
    openPlaylists()
  }
}

async function finishWorkout() {
  if (sessionId.value) {
    try {
      await api.finishSession(sessionId.value, {
        duration_seconds: elapsedSeconds.value,
        notes: `累计容量 ${totalVolume.value}kg`,
      })
    } catch {
      // ignore offline
    }
  }
  uni.removeStorageSync('scifit_active_workout_backup')
  uni.showModal({
    title: '训练完成！',
    content: `本次训练时长 ${formattedElapsed.value}，总容量 ${totalVolume.value} kg，打破 ${prCount.value} 项 PR！`,
    showCancel: false,
    success: () => {
      uni.redirectTo({ url: '/pages/analytics/index' })
    },
  })
}
</script>

<style scoped lang="scss">
.stats-bar {
  display: flex;
  justify-content: space-around;
  text-align: center;
}
.music-strip {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16rpx;
  padding: 20rpx 24rpx;
}
.music-title {
  font-size: 26rpx;
  font-weight: 700;
  color: #1f2937;
}
.stat-col {
  display: flex;
  flex-direction: column;
}
.stat-val {
  font-size: 36rpx;
  font-weight: 800;
  color: #34d399;
}
.pr-val {
  color: #fbbf24;
}
.set-header,
.set-row {
  display: flex;
  align-items: center;
  gap: 8rpx;
  padding: 12rpx 0;
  text-align: center;
}
.set-header {
  font-size: 22rpx;
  color: #94a3b8;
  border-bottom: 1px solid rgba(148, 163, 184, 0.14);
}
.set-row {
  border-bottom: 1px solid rgba(148, 163, 184, 0.08);
}
.set-done {
  background: rgba(16, 185, 129, 0.08);
  border-radius: 12rpx;
}
.col-set { width: 48rpx; font-weight: 600; }
.col-prev { width: 130rpx; font-size: 22rpx; }
.col-inp { flex: 1; }
.col-rpe { width: 90rpx; }
.col-act { width: 72rpx; }
.num-input {
  background: #f3f4f6;
  border: 1px solid #e5e7eb;
  border-radius: 10rpx;
  padding: 10rpx 6rpx;
  color: #1f2937;
  font-size: 26rpx;
}
.check-btn {
  width: 60rpx;
  height: 60rpx;
  line-height: 60rpx;
  border-radius: 14rpx;
  background: #f3f4f6;
  color: #6b7280;
  font-weight: 700;
  margin: 0 auto;
}
.check-btn.checked {
  background: #10b981;
  color: #ffffff;
}
.add-set-btn {
  text-align: center;
  color: #6c5ce7;
  font-size: 26rpx;
  padding-top: 16rpx;
  font-weight: 600;
}
.rest-bar {
  position: fixed;
  left: 24rpx;
  right: 24rpx;
  bottom: 32rpx;
  background: #ffffff;
  border: 2rpx solid #6c5ce7;
  border-radius: 24rpx;
  padding: 20rpx 28rpx;
  display: flex;
  justify-content: space-between;
  align-items: center;
  box-shadow: 0 12rpx 32rpx rgba(108, 92, 231, 0.16);
}
.rest-time {
  font-size: 40rpx;
  font-weight: 800;
  color: #6c5ce7;
}
.rest-actions {
  display: flex;
  gap: 12rpx;
}
.rest-pill {
  padding: 10rpx 18rpx;
  border-radius: 12rpx;
  background: #f3f4f6;
  color: #374151;
  font-size: 24rpx;
}
.rest-pill.skip {
  background: rgba(239, 68, 68, 0.2);
  color: #f87171;
}
</style>

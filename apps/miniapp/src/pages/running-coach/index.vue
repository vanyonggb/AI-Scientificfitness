<template>
  <view class="page-wrap">
    <view class="card">
      <view class="card-title">3. AI 实时语音陪跑教练（TTS 播报）</view>
      <view class="form-row">
        <view class="field"><text class="label">当前公里</text><input v-model.number="form.km" type="number" class="inp" /></view>
        <view class="field"><text class="label">当前配速</text><input v-model="form.pace" class="inp" /></view>
        <view class="field"><text class="label">实时心率</text><input v-model.number="form.hr" type="number" class="inp" /></view>
      </view>
      <view class="field" style="margin-bottom: 18rpx;">
        <text class="label">跑者体感状态</text>
        <input v-model="form.status" class="inp" />
      </view>
      <view class="btn-row">
        <view class="btn-primary" style="flex: 1;" @click="generateCue">生成实时语音文本</view>
        <view class="btn-secondary" @click="speakAll">🔊 朗读播报</view>
      </view>
    </view>

    <view v-if="cue" class="card" v-for="seg in cue.segments" :key="seg.type">
      <view class="row-between">
        <text class="badge">{{ seg.label }}</text>
        <text class="sub-text">{{ seg.char_count }} / 40 字</text>
      </view>
      <view class="spoken-text">“{{ seg.text }}”</view>
    </view>

    <!-- Running BGM Playlist Card (Playable) -->
    <view class="card bgm-card">
      <view style="flex: 1;" @click="goPlaylists">
        <view class="bgm-title">
          🎵 {{ player.currentTrack ? player.currentTrack.title : (runPlaylist?.title || '180BPM 跑步歌单') }}
        </view>
        <view class="sub-text">
          {{ player.isPlaying ? '正在陪跑播放 · 点击管理歌单' : '点击右侧直接播放内置/本地上传歌曲' }}
        </view>
      </view>
      <view class="badge" @click="toggleRunMusic">{{ player.isPlaying ? '⏸ 暂停' : '▶ 播放' }}</view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { reactive, ref } from 'vue'
import { api } from '@/api/client'
import { usePlayerStore } from '@/stores/player'

const player = usePlayerStore()

const form = reactive({
  km: 3,
  pace: "6'30\"",
  hr: 158,
  status: '呼吸急促',
})
const cue = ref<any>(null)
const runPlaylist = ref<any>(null)

api.listPlaylists('running').then((pls: any[]) => {
  runPlaylist.value = pls[0] || null
}).catch(() => {})

function goPlaylists() {
  uni.navigateTo({ url: '/pages/playlists/index' })
}

function toggleRunMusic() {
  if (player.currentTrack) {
    player.togglePlay()
  } else if (runPlaylist.value) {
    player.playPlaylist(runPlaylist.value, 0)
  } else {
    goPlaylists()
  }
}

async function generateCue() {
  cue.value = await api.generateRunningCue(form)
}

function speakAll() {
  if (!cue.value?.full_tts_script) return
  // #ifdef H5
  if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
    window.speechSynthesis.cancel()
    const utter = new SpeechSynthesisUtterance(cue.value.full_tts_script)
    utter.lang = 'zh-CN'
    utter.rate = 1.05
    window.speechSynthesis.speak(utter)
    uni.showToast({ title: '正在语音播报...', icon: 'none' })
    return
  }
  // #endif
  uni.showToast({ title: '已生成 TTS 文本，真机接入语音引擎即可播报', icon: 'none' })
}

generateCue()
</script>

<style scoped lang="scss">
.form-row { display: flex; gap: 12rpx; margin-bottom: 14rpx; }
.field { flex: 1; }
.label { display: block; font-size: 22rpx; color: #94a3b8; margin-bottom: 8rpx; }
.inp { background: #f3f4f6; border: 1px solid #e5e7eb; border-radius: 14rpx; padding: 12rpx 14rpx; color: #111827; }
.btn-row { display: flex; gap: 14rpx; align-items: center; }
.row-between { display: flex; justify-content: space-between; align-items: center; margin-bottom: 12rpx; }
.spoken-text { font-size: 30rpx; font-weight: 700; color: #1f2937; line-height: 1.6; }
.bgm-card { display: flex; justify-content: space-between; align-items: center; gap: 16rpx; }
.bgm-title { font-size: 26rpx; font-weight: 700; color: #111827; margin-bottom: 4rpx; }
</style>

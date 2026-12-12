<template>
  <view class="page-wrap detail-page">
    <!-- Playlist Hero Cover Card -->
    <view v-if="playlist" class="hero-card">
      <view class="hero-top">
        <view class="cover-box">🎵</view>
        <view class="hero-meta">
          <view class="tag-row">
            <text class="hero-tag">{{ playlist.platform_label }}</text>
            <text class="hero-tag">{{ playlist.bpm_tag }}</text>
          </view>
          <view class="hero-title">{{ playlist.title }}</view>
          <view class="hero-sub">共 {{ (playlist.tracks || []).length }} 首可播歌曲</view>
        </view>
      </view>

      <view class="hero-actions">
        <view class="hero-btn main" @click="player.playPlaylist(playlist, 0)">
          ▶ 播放全部
        </view>
        <view class="hero-btn" @click="pickAndUploadAudio">
          + 批量导入歌曲
        </view>
        <view class="hero-btn" @click="showUrlModal = true">
          + 音频直链
        </view>
      </view>
    </view>

    <!-- Song List inside the Playlist -->
    <view v-if="playlist" class="card song-list-card">
      <view class="list-head">
        <text class="card-title" style="margin-bottom: 0;">歌曲列表（点击即播）</text>
        <text class="sub-text">{{ player.isPlaying ? '播放中 🔊' : '点击任意歌曲播放' }}</text>
      </view>

      <view
        v-for="(t, idx) in playlist.tracks || []"
        :key="t.id"
        :class="['song-row', isCurrentTrack(t.id) ? 'song-playing' : '']"
        @click="player.playPlaylist(playlist, idx)"
      >
        <text class="song-idx">{{ String(idx + 1).padStart(2, '0') }}</text>
        <view class="song-info">
          <view class="song-name">
            {{ isCurrentTrack(t.id) && player.isPlaying ? '🔊 ' : '' }}{{ t.title }}
          </view>
          <view class="sub-text">{{ t.artist }} · {{ sourceLabel(t.source_type) }}</view>
        </view>
        <view class="song-right">
          <text class="play-icon">{{ isCurrentTrack(t.id) && player.isPlaying ? '⏸' : '▶' }}</text>
          <text class="del-icon" @click.stop="removeTrack(t.id)">✕</text>
        </view>
      </view>

      <view v-if="!(playlist.tracks || []).length" class="empty-tip">
        暂无歌曲，点上方「+ 上传本地歌曲」导入你的 MP3/M4A 立即开听
      </view>
    </view>

    <!-- Add Direct Audio URL Modal -->
    <view v-if="showUrlModal" class="modal-mask" @click.self="showUrlModal = false">
      <view class="modal-card">
        <view class="card-title">添加可播放音频直链 (.mp3 / .m4a / .wav)</view>
        <input v-model="trackForm.title" placeholder="歌曲名称" class="inp" style="margin-bottom: 12rpx;" />
        <input v-model="trackForm.artist" placeholder="歌手（选填）" class="inp" style="margin-bottom: 12rpx;" />
        <input v-model="trackForm.audio_url" placeholder="https://.../song.mp3" class="inp" style="margin-bottom: 18rpx;" />
        <view class="btn-primary" @click="submitTrackUrl">添加到歌单</view>
      </view>
    </view>

    <!-- Floating Audio Player Dock -->
    <view v-if="player.currentTrack" class="player-dock">
      <view class="player-top">
        <view class="player-info">
          <view class="player-title">🎵 {{ player.currentTrack.title }}</view>
          <view class="player-sub">
            {{ player.currentTrack.artist }} · {{ formatSec(player.currentTime) }} / {{ formatSec(player.duration) }}
          </view>
        </view>
        <view class="player-controls">
          <view class="ctrl-btn" @click="player.prev()">⏮</view>
          <view class="ctrl-btn main" @click="player.togglePlay()">
            {{ player.isPlaying ? '⏸' : '▶' }}
          </view>
          <view class="ctrl-btn" @click="player.next()">⏭</view>
        </view>
      </view>
      <view class="prog-bg">
        <view class="prog-fill" :style="{ width: player.progressPct + '%' }" />
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { reactive, ref } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { api } from '@/api/client'
import { usePlayerStore } from '@/stores/player'

const player = usePlayerStore()
const playlistId = ref<number>(0)
const playlist = ref<any>(null)
const showUrlModal = ref(false)
const trackForm = reactive({ title: '', artist: '', audio_url: '' })

onLoad((opts: any) => {
  playlistId.value = Number(opts?.id || 0)
  if (playlistId.value) loadDetail()
})

async function loadDetail() {
  try {
    playlist.value = await api.getPlaylistDetail(playlistId.value)
  } catch {
    uni.showToast({ title: '加载歌单失败', icon: 'none' })
  }
}

function isCurrentTrack(id: number) {
  return player.currentTrack?.id === id
}

function sourceLabel(src: string) {
  if (src === 'upload') return '本地上传'
  if (src === 'direct_url') return '音频直链'
  return '内置可播音轨'
}

function formatSec(sec: number) {
  const m = String(Math.floor(sec / 60)).padStart(2, '0')
  const s = String(sec % 60).padStart(2, '0')
  return `${m}:${s}`
}

function pickAndUploadAudio() {
  if (!playlistId.value) return
  // #ifdef MP-WEIXIN
  // WeChat Mini-Program: batch select up to 9 local audio files from WeChat chat
  // @ts-ignore
  wx.chooseMessageFile({
    count: 9,
    type: 'file',
    extension: ['mp3', 'wav', 'm4a', 'aac'],
    success: async (res: any) => {
      const files = res.tempFiles || []
      if (!files.length) return
      uni.showLoading({ title: `正在导入 ${files.length} 首歌曲...` })
      let okCount = 0
      try {
        for (const f of files) {
          await api.uploadTrackFile(playlistId.value, f.path, f.name?.replace(/\.[^.]+$/, '') || '本地歌曲')
          okCount += 1
        }
        uni.showToast({ title: `成功导入 ${okCount} 首歌曲`, icon: 'success' })
        await loadDetail()
      } catch {
        uni.showToast({ title: `已导入 ${okCount} 首，部分文件格式不支持`, icon: 'none' })
        await loadDetail()
      } finally {
        uni.hideLoading()
      }
    },
  })
  return
  // #endif

  // #ifdef H5
  const input = document.createElement('input')
  input.type = 'file'
  input.multiple = true
  input.accept = '.mp3,.wav,.m4a,.aac,.ogg,audio/*'
  input.onchange = async () => {
    const files = Array.from(input.files || [])
    if (!files.length) return
    uni.showLoading({ title: `正在导入 ${files.length} 首歌曲...` })
    let okCount = 0
    try {
      for (const file of files) {
        const fd = new FormData()
        fd.append('file', file)
        fd.append('title', file.name.replace(/\.[^.]+$/, ''))
        fd.append('artist', '本地导入')
        const resp = await fetch(`/api/v1/playlists/${playlistId.value}/tracks/upload`, {
          method: 'POST',
          body: fd,
        })
        if (resp.ok) okCount += 1
      }
      uni.showToast({ title: `成功导入 ${okCount} 首歌曲，点击即可播放！`, icon: 'success' })
      await loadDetail()
    } catch {
      uni.showToast({ title: '导入失败，请确认格式为 MP3/WAV/M4A', icon: 'none' })
    } finally {
      uni.hideLoading()
    }
  }
  input.click()
  // #endif
}

async function submitTrackUrl() {
  if (!playlistId.value || !trackForm.title.trim() || !trackForm.audio_url.trim()) {
    uni.showToast({ title: '请填写歌名和音频直链', icon: 'none' })
    return
  }
  await api.addTrackByUrl(playlistId.value, {
    title: trackForm.title,
    artist: trackForm.artist || '音频直链',
    audio_url: trackForm.audio_url,
  })
  showUrlModal.value = false
  trackForm.title = ''
  trackForm.artist = ''
  trackForm.audio_url = ''
  uni.showToast({ title: '已加入歌单', icon: 'success' })
  await loadDetail()
}

async function removeTrack(id: number) {
  await api.deleteTrack(id)
  await loadDetail()
}
</script>

<style scoped lang="scss">
.detail-page {
  padding-bottom: 200rpx;
}
.hero-card {
  background: #ffffff;
  border: 1rpx solid rgba(0, 0, 0, 0.04);
  box-shadow: 0 8rpx 24rpx rgba(0, 0, 0, 0.03);
  border-radius: 44rpx;
  padding: 32rpx;
  color: #1d1d1f;
  margin-bottom: 24rpx;
}
.hero-top {
  display: flex;
  gap: 22rpx;
  align-items: center;
  margin-bottom: 24rpx;
}
.cover-box {
  width: 124rpx;
  height: 124rpx;
  border-radius: 30rpx;
  background: #f5f5f7;
  color: #2454d6;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 54rpx;
  flex-shrink: 0;
}
.hero-meta {
  flex: 1;
}
.tag-row {
  display: flex;
  gap: 10rpx;
  margin-bottom: 8rpx;
}
.hero-tag {
  font-size: 20rpx;
  background: rgba(36, 84, 214, 0.08);
  color: #2454d6;
  font-weight: 600;
  padding: 4rpx 14rpx;
  border-radius: 999rpx;
}
.hero-title {
  font-size: 36rpx;
  font-weight: 700;
  color: #1d1d1f;
  line-height: 1.3;
}
.hero-sub {
  font-size: 23rpx;
  color: #86868b;
  margin-top: 6rpx;
}
.hero-actions {
  display: flex;
  gap: 12rpx;
}
.hero-btn {
  flex: 1;
  text-align: center;
  padding: 14rpx 0;
  border-radius: 999rpx;
  font-size: 23rpx;
  font-weight: 600;
  background: #f5f5f7;
  color: #1d1d1f;
}
.hero-btn.main {
  background: #2454d6;
  color: #ffffff;
}
.list-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16rpx;
}
.song-row {
  display: flex;
  align-items: center;
  gap: 16rpx;
  padding: 20rpx 12rpx;
  border-top: 1px solid #f1f5f9;
}
.song-playing {
  background: #f5f3ff;
  border-radius: 16rpx;
}
.song-idx {
  width: 44rpx;
  font-size: 24rpx;
  font-weight: 700;
  color: #9ca3af;
  text-align: center;
}
.song-info {
  flex: 1;
}
.song-name {
  font-size: 28rpx;
  font-weight: 700;
  color: #111827;
}
.song-right {
  display: flex;
  align-items: center;
  gap: 16rpx;
}
.play-icon {
  color: #6c5ce7;
  font-size: 28rpx;
}
.del-icon {
  color: #9ca3af;
  font-size: 24rpx;
  padding: 6rpx;
}
.empty-tip {
  text-align: center;
  padding: 40rpx 20rpx;
  color: #9ca3af;
  font-size: 25rpx;
}
.modal-mask {
  position: fixed;
  inset: 0;
  background: rgba(15, 23, 42, 0.55);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 40rpx;
  z-index: 99;
}
.modal-card {
  width: 100%;
  background: #ffffff;
  border-radius: 26rpx;
  padding: 28rpx;
}
.inp {
  background: #f3f4f6;
  border-radius: 16rpx;
  padding: 16rpx 20rpx;
  color: #111827;
  font-size: 26rpx;
}
.player-dock {
  position: fixed;
  left: 20rpx;
  right: 20rpx;
  bottom: 24rpx;
  background: #1f2937;
  color: #ffffff;
  border-radius: 24rpx;
  padding: 18rpx 24rpx;
  box-shadow: 0 12rpx 32rpx rgba(15, 23, 42, 0.25);
  z-index: 50;
}
.player-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16rpx;
}
.player-info {
  flex: 1;
  overflow: hidden;
}
.player-title {
  font-size: 26rpx;
  font-weight: 700;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.player-sub {
  font-size: 21rpx;
  color: #9ca3af;
  margin-top: 2rpx;
}
.player-controls {
  display: flex;
  align-items: center;
  gap: 14rpx;
}
.ctrl-btn {
  width: 56rpx;
  height: 56rpx;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.12);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 26rpx;
}
.ctrl-btn.main {
  width: 68rpx;
  height: 68rpx;
  background: #10b981;
  font-size: 30rpx;
}
.prog-bg {
  height: 6rpx;
  background: rgba(255, 255, 255, 0.18);
  border-radius: 999rpx;
  overflow: hidden;
  margin-top: 14rpx;
}
.prog-fill {
  height: 100%;
  background: #10b981;
}
</style>

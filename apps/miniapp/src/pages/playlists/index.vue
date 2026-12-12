<template>
  <view class="page-wrap playlist-page">
    <!-- My Imported Playlists (Click to Enter Song List & Play) -->
    <view class="card">
      <view class="row-between" style="margin-bottom: 18rpx;">
        <text class="card-title" style="margin-bottom: 0;">🎵 我的运动歌单（{{ playlists.length }}）</text>
        <text class="sub-text">点击歌单进入选歌播放</text>
      </view>

      <view
        v-for="pl in playlists"
        :key="pl.id"
        class="pl-card-wrap"
      >
        <view class="pl-entry" @click="openDetail(pl.id)">
          <view class="pl-cover">🎵</view>
          <view class="pl-body">
            <view class="pl-tags">
              <text :class="['plat-tag', pl.platform]">{{ pl.platform_label }}</text>
              <text class="scene-tag">{{ sceneLabel(pl.scene) }}</text>
              <text v-if="pl.is_default" class="default-tag">默认</text>
            </view>
            <view class="pl-title">{{ pl.title }}</view>
            <view class="sub-text">共 {{ (pl.tracks || []).length }} 首可播歌曲 · {{ pl.bpm_tag }}</view>
          </view>
          <view class="pl-right">
            <view class="play-circle" @click.stop="player.playPlaylist(pl, 0)">▶</view>
            <text class="enter-arrow">进入 ›</text>
          </view>
        </view>
        <view class="pl-footer">
          <view class="foot-btn" @click.stop="openRename(pl)">✏️ 改名</view>
          <view v-if="!pl.is_default" class="foot-btn" @click.stop="setDefault(pl.id)">⭐ 设为默认</view>
          <view class="foot-btn danger" @click.stop="confirmDelete(pl)">🗑️ 删除</view>
        </view>
      </view>
    </view>

    <!-- Create / Import New Playlist -->
    <view class="card">
      <view class="card-title">➕ 导入 / 新建运动歌单</view>
      <view class="sub-text" style="margin-bottom: 14rpx;">
        创建后将自动进入歌单详情页，可直接点歌播放或上传你的本地 MP3/WAV/M4A 歌曲。
      </view>
      <view class="chip-row">
        <view
          v-for="p in platforms"
          :key="p.code"
          :class="['chip', form.platform === p.code ? 'chip-on' : '']"
          @click="form.platform = p.code"
        >
          {{ p.icon }} {{ p.label }}
        </view>
      </view>
      <input v-model="form.title" placeholder="歌单名称（例如：周三练背燃脂战歌）" class="inp" />
      <input v-model="form.share_text" placeholder="选填：粘贴 MP3 音频直链或网易云/QQ歌单来源" class="inp" style="margin-top: 12rpx;" />
      <view class="chip-row" style="margin-top: 14rpx;">
        <view
          v-for="s in scenes"
          :key="s.code"
          :class="['chip', form.scene === s.code ? 'chip-on' : '']"
          @click="form.scene = s.code"
        >
          {{ s.label }}
        </view>
      </view>
      <view style="margin-top: 18rpx;">
        <van-button type="primary" block round :loading="submitting" @click="createAndEnter">
          导入并进入歌单选歌播放
        </van-button>
      </view>
    </view>

    <!-- Rename Playlist Modal -->
    <view v-if="renameTarget" class="modal-mask" @click.self="renameTarget = null">
      <view class="modal-card">
        <view class="card-title">修改歌单名称</view>
        <input v-model="renameTitle" placeholder="输入新的歌单名称" class="inp" style="margin-bottom: 20rpx;" />
        <view style="display: flex; gap: 16rpx;">
          <view style="flex: 1;">
            <van-button type="default" block round @click="renameTarget = null">取消</van-button>
          </view>
          <view style="flex: 1;">
            <van-button type="primary" block round @click="submitRename">保存改名</van-button>
          </view>
        </view>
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
import { onShow } from '@dcloudio/uni-app'
import { api } from '@/api/client'
import { usePlayerStore } from '@/stores/player'

const player = usePlayerStore()
const playlists = ref<any[]>([])
const submitting = ref(false)
const renameTarget = ref<any>(null)
const renameTitle = ref('')

const form = reactive({
  platform: 'netease',
  title: '',
  share_text: '',
  scene: 'strength',
  bpm_tag: '140-160 BPM',
  notes: '',
  is_default: true,
})

const platforms = [
  { code: 'netease', label: '网易云', icon: '🔴' },
  { code: 'qq_music', label: 'QQ音乐', icon: '🟢' },
  { code: 'kugou', label: '酷狗', icon: '🔵' },
  { code: 'other', label: '本地歌单', icon: '🎵' },
]

const scenes = [
  { code: 'strength', label: '力量增肌' },
  { code: 'running', label: '有氧慢跑' },
  { code: 'hiit', label: 'HIIT燃脂' },
  { code: 'yoga', label: '瑜伽拉伸' },
]

function sceneLabel(code: string) {
  return scenes.find((s) => s.code === code)?.label || '通用训练'
}

function formatSec(sec: number) {
  const m = String(Math.floor(sec / 60)).padStart(2, '0')
  const s = String(sec % 60).padStart(2, '0')
  return `${m}:${s}`
}

async function loadPlaylists() {
  try {
    playlists.value = await api.listPlaylists()
  } catch {
    // offline
  }
}

onShow(() => {
  loadPlaylists()
})

function openDetail(id: number) {
  uni.navigateTo({ url: `/pages/playlist-detail/index?id=${id}` })
}

function openRename(pl: any) {
  renameTarget.value = pl
  renameTitle.value = pl.title || ''
}

async function submitRename() {
  const newName = renameTitle.value.trim()
  if (!renameTarget.value || !newName) {
    uni.showToast({ title: '歌单名称不能为空', icon: 'none' })
    return
  }
  await api.updatePlaylist(renameTarget.value.id, { title: newName })
  renameTarget.value = null
  uni.showToast({ title: '改名成功', icon: 'success' })
  await loadPlaylists()
}

async function setDefault(id: number) {
  await api.setDefaultPlaylist(id)
  uni.showToast({ title: '已设为默认歌单', icon: 'success' })
  await loadPlaylists()
}

function confirmDelete(pl: any) {
  uni.showModal({
    title: '删除歌单',
    content: `确定要删除歌单「${pl.title}」及其全部曲目吗？`,
    confirmColor: '#ef4444',
    success: async (res) => {
      if (res.confirm) {
        await api.deletePlaylist(pl.id)
        uni.showToast({ title: '已删除歌单', icon: 'none' })
        await loadPlaylists()
      }
    },
  })
}

async function createAndEnter() {
  if (!form.title.trim()) {
    uni.showToast({ title: '请先输入歌单名称', icon: 'none' })
    return
  }
  submitting.value = true
  try {
    const created = await api.createPlaylist({ ...form })
    form.title = ''
    form.share_text = ''
    uni.showToast({ title: '歌单已导入！', icon: 'success' })
    openDetail(created.id)
  } finally {
    submitting.value = false
  }
}
</script>

<style scoped lang="scss">
.playlist-page {
  padding-bottom: 200rpx;
}
.row-between {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.pl-card-wrap {
  background: #f9fafb;
  border-radius: 22rpx;
  margin-bottom: 16rpx;
  overflow: hidden;
  border: 1px solid #f1f5f9;
}
.pl-entry {
  display: flex;
  align-items: center;
  gap: 18rpx;
  padding: 20rpx 16rpx 14rpx;
}
.pl-footer {
  display: flex;
  justify-content: flex-end;
  gap: 14rpx;
  padding: 12rpx 16rpx 16rpx;
  border-top: 1px solid #f1f5f9;
}
.foot-btn {
  font-size: 22rpx;
  color: #4b5563;
  background: #ffffff;
  border: 1px solid #e5e7eb;
  padding: 6rpx 18rpx;
  border-radius: 999rpx;
}
.foot-btn.danger {
  color: #ef4444;
  border-color: #fecaca;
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
.pl-cover {
  width: 96rpx;
  height: 96rpx;
  border-radius: 20rpx;
  background: linear-gradient(135deg, #7c5cff, #6c5ce7);
  color: #ffffff;
  font-size: 44rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}
.pl-body {
  flex: 1;
  min-width: 0;
}
.pl-tags {
  display: flex;
  align-items: center;
  gap: 8rpx;
  margin-bottom: 6rpx;
}
.plat-tag {
  font-size: 20rpx;
  font-weight: 700;
  padding: 2rpx 12rpx;
  border-radius: 999rpx;
  background: #e5e7eb;
  color: #1f2937;
}
.plat-tag.qq_music { background: #ecfdf5; color: #059669; }
.plat-tag.netease { background: #fef2f2; color: #dc2626; }
.plat-tag.kugou { background: #eff6ff; color: #2563eb; }
.scene-tag {
  font-size: 20rpx;
  padding: 2rpx 10rpx;
  border-radius: 999rpx;
  background: #f3f0ff;
  color: #6c5ce7;
}
.default-tag {
  font-size: 20rpx;
  padding: 2rpx 10rpx;
  border-radius: 999rpx;
  background: #10b981;
  color: #ffffff;
}
.pl-title {
  font-size: 29rpx;
  font-weight: 700;
  color: #111827;
  margin-bottom: 4rpx;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.pl-right {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8rpx;
  flex-shrink: 0;
}
.play-circle {
  width: 60rpx;
  height: 60rpx;
  border-radius: 50%;
  background: #6c5ce7;
  color: #ffffff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24rpx;
}
.enter-arrow {
  font-size: 21rpx;
  color: #6b7280;
}
.chip-row {
  display: flex;
  flex-wrap: wrap;
  gap: 12rpx;
  margin-bottom: 14rpx;
}
.chip {
  padding: 8rpx 20rpx;
  border-radius: 999rpx;
  background: #f3f4f6;
  color: #4b5563;
  font-size: 23rpx;
}
.chip-on {
  background: #f3f0ff;
  color: #6c5ce7;
  border: 1px solid #6c5ce7;
  font-weight: 600;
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

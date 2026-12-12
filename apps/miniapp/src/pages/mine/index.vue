<template>
  <view class="page-wrap">
    <!-- Apple Editorial Header + WeChat Login + Avatar Upload -->
    <view class="mine-head">
      <view class="head-left" @click="handleHeaderTap">
        <view class="page-heading">{{ isLoggedIn ? (profile?.nickname || 'SciFit Member') : '我的' }}</view>
        <view class="auth-row">
          <text v-if="isLoggedIn" class="badge-soft">微信已连接</text>
          <text v-else class="badge" @click.stop="openLoginModal">微信一键登录</text>
          <text v-if="isLoggedIn" class="micro-label" @click.stop="logout">退出</text>
          <text v-else class="micro-label">同步数据与歌单</text>
        </view>
      </view>

      <!-- Minimalist Avatar Upload (Opens Reliable Picker Sheet) -->
      <view class="avatar-wrap" @click="showAvatarModal = true">
        <view class="avatar-btn">
          <image v-if="avatarDisplayUrl" :src="avatarDisplayUrl" mode="aspectFill" class="avatar-img" />
          <view v-else-if="avatarPresetGlyph" class="avatar-preset-circle" :style="{ background: avatarPresetBg }">
            {{ avatarPresetGlyph }}
          </view>
          <text v-else class="avatar-glyph">○</text>
          <view class="cam-dot">+</view>
        </view>
      </view>
    </view>

    <!-- Bento Grid (Matches Reference Right Phone: Membership) -->
    <view class="bento-grid">
      <!-- 1. Span 2: Hero Metric + Progress Bar ("1,280 pts / Private Tier") -->
      <view class="bento-card span-2" @click="goPage('/pages/analytics/index')">
        <view class="hero-metric-row">
          <view class="metric-num">{{ overview?.total_volume_kg ?? 0 }} <text class="unit-lg">kg</text></view>
          <text class="badge-soft">{{ goalLabel }}</text>
        </view>
        <view class="micro-label" style="margin: 8rpx 0 24rpx;">
          近 7 天累计训练容量 · 完成 {{ overview?.session_count ?? 0 }} 次训练 · 打破 {{ overview?.pr_count ?? 0 }} 项 PR
        </view>
        <view class="linear-track">
          <view class="linear-fill" :style="{ width: volumeProgressPct + '%' }" />
        </view>
      </view>

      <!-- 2. Left Tall Card (Row Span 2): Vertical Activity Bars -->
      <view class="bento-card row-span-2 activity-bento" @click="goPage('/pages/analytics/index')">
        <view class="bars-wrap">
          <view v-for="(h, i) in barHeights" :key="i" class="bar-track">
            <view class="bar-fill" :style="{ height: h + '%' }" />
          </view>
        </view>
        <view>
          <view class="bento-label-strong">Activity</view>
          <view class="micro-label">本周训练活跃度</view>
        </view>
      </view>

      <!-- 3. Right Top Compact Card: iOS Toggle Switch for Workout Music -->
      <view class="bento-card switch-bento" @click="togglePlaylistMusic">
        <view class="switch-row">
          <view :class="['ios-switch', player.isPlaying ? 'on' : '']">
            <view class="ios-knob" />
          </view>
        </view>
        <view>
          <view class="bento-label-strong">训练音乐</view>
          <view class="micro-label">{{ player.isPlaying ? '正在播放' : '点击一键开播' }}</view>
        </view>
      </view>

      <!-- 4. Right Bottom Compact Card: iOS Toggle Switch for Home Mode -->
      <view class="bento-card switch-bento" @click="toggleHomeMode">
        <view class="switch-row">
          <view :class="['ios-switch', isHomeMode ? 'on' : '']">
            <view class="ios-knob" />
          </view>
        </view>
        <view>
          <view class="bento-label-strong">居家模式</view>
          <view class="micro-label">{{ isHomeMode ? '哑铃/徒手优先' : '商业健身房' }}</view>
        </view>
      </view>

      <!-- 5. Span 2: Pass Row — Workout Playlists ("Member Pass >") -->
      <view class="bento-card span-2 pass-bento" @click="goPage('/pages/playlists/index')">
        <view>
          <view class="bento-label-strong">我的运动歌单</view>
          <view class="micro-label">共 {{ playlists.length }} 个歌单 · 支持本地导入、选歌与实时播放</view>
        </view>
        <view class="pass-right">
          <text class="pass-count">{{ playlists.length }}</text>
          <text class="chevron">›</text>
        </view>
      </view>

      <!-- 6. Span 2: 3-Column Minimalist Utility Dock -->
      <view class="bento-card span-2 dock-3-card">
        <view class="dock-3-item" @click="goPage('/pages/profile/index')">
          <view class="dock-glyph">◎</view>
          <text class="dock-label">身体档案</text>
        </view>
        <view class="dock-divider" />
        <view class="dock-3-item" @click="goPage('/pages/health-report/index')">
          <view class="dock-glyph">◔</view>
          <text class="dock-label">健康周报</text>
        </view>
        <view class="dock-divider" />
        <view class="dock-3-item" @click="goPage('/pages/commerce/index')">
          <view class="dock-glyph">◇</view>
          <text class="dock-label">装备与会员</text>
        </view>
      </view>
    </view>

    <!-- Avatar Switcher Modal (Album Upload + WeChat Picker + Minimalist Presets) -->
    <view v-if="showAvatarModal" class="modal-mask" @click.self="showAvatarModal = false">
      <view class="modal-card">
        <view class="modal-head">
          <text class="card-title" style="margin-bottom: 0;">更换头像</text>
          <text class="close-x" @click="showAvatarModal = false">✕</text>
        </view>
        <view class="micro-label" style="margin: 10rpx 0 22rpx;">
          支持从本地相册/拍照上传，或直接选用极简预设头像
        </view>

        <view style="display: flex; flex-direction: column; gap: 16rpx; margin-bottom: 24rpx;">
          <view class="btn-primary" @click="chooseAvatarFromAlbum">从相册 / 拍照上传头像</view>
          <!-- #ifdef MP-WEIXIN -->
          <button class="wx-avatar-opt" open-type="chooseAvatar" @chooseavatar="onWeChatChooseAvatar">
            获取微信原生头像（正式号可用）
          </button>
          <!-- #endif -->
        </view>

        <view class="micro-label" style="margin-bottom: 14rpx;">极简预设头像（点击即切换）</view>
        <view class="preset-grid">
          <view
            v-for="p in avatarPresets"
            :key="p.id"
            class="preset-item"
            :style="{ background: p.bg }"
            @click="selectPresetAvatar(p)"
          >
            {{ p.glyph }}
          </view>
        </view>
      </view>
    </view>

    <!-- WeChat Login Authorization Modal -->
    <view v-if="showLoginModal" class="modal-mask" @click.self="showLoginModal = false">
      <view class="modal-card">
        <view class="modal-head">
          <text class="card-title" style="margin-bottom: 0;">微信授权登录</text>
          <text class="close-x" @click="showLoginModal = false">✕</text>
        </view>
        <view class="micro-label" style="margin: 10rpx 0 20rpx;">
          登录后云端同步训练日志、PR 记录、身体档案与个人运动歌单。
        </view>
        <input
          v-model="loginNickname"
          type="nickname"
          placeholder="输入或自动获取微信昵称"
          class="nick-input"
        />
        <view style="margin-top: 24rpx;">
          <view class="btn-primary" @click="confirmWeChatLogin">
            {{ loggingIn ? '授权登录中...' : '确认授权登录' }}
          </view>
        </view>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { api } from '@/api/client'
import { useFitnessStore } from '@/stores/fitness'
import { usePlayerStore } from '@/stores/player'

const store = useFitnessStore()
const player = usePlayerStore()
const profile = computed(() => store.profile)
const overview = ref<any>(null)
const playlists = ref<any[]>([])

const isLoggedIn = ref<boolean>(Boolean(uni.getStorageSync('scifit_wx_token')))
const showLoginModal = ref(false)
const showAvatarModal = ref(false)
const loggingIn = ref(false)
const loginNickname = ref('')
const localAvatarPreview = ref<string>(uni.getStorageSync('scifit_avatar_local') || '')

const avatarPresets = [
  { id: 'preset:SF:#1D1D1F', glyph: 'SF', bg: '#1D1D1F' },
  { id: 'preset:PRO:#2454D6', glyph: 'PRO', bg: '#2454D6' },
  { id: 'preset:RUN:#0F766E', glyph: 'RUN', bg: '#0F766E' },
  { id: 'preset:GYM:#334155', glyph: 'GYM', bg: '#334155' },
  { id: 'preset:AI:#4338CA', glyph: 'AI', bg: '#4338CA' },
  { id: 'preset:FIT:#0369A1', glyph: 'FIT', bg: '#0369A1' },
]

const rawAvatarVal = computed(() => localAvatarPreview.value || profile.value?.avatar_url || '')
const avatarDisplayUrl = computed(() =>
  rawAvatarVal.value && !rawAvatarVal.value.startsWith('preset:') ? rawAvatarVal.value : ''
)
const avatarPresetGlyph = computed(() =>
  rawAvatarVal.value.startsWith('preset:') ? rawAvatarVal.value.split(':')[1] : ''
)
const avatarPresetBg = computed(() =>
  rawAvatarVal.value.startsWith('preset:') ? rawAvatarVal.value.split(':')[2] : '#1D1D1F'
)
const isHomeMode = computed(() => profile.value?.equipment === 'home_dumbbell' || profile.value?.equipment === 'bodyweight')

const volumeProgressPct = computed(() => {
  const vol = Number(overview.value?.total_volume_kg || 0)
  return Math.max(12, Math.min(100, Math.round((vol / 5000) * 100)))
})

const barHeights = computed(() => {
  const vols = overview.value?.muscle_volume || []
  if (vols.length >= 6) {
    return vols.slice(0, 6).map((m: any) => Math.max(20, Math.min(92, Math.round((m.effective_sets / Math.max(m.mav, 1)) * 100))))
  }
  return [45, 70, 88, 50, 65, 82]
})

const goalLabel = computed(() => {
  const map: Record<string, string> = {
    hypertrophy: '科学增肌',
    fat_loss: '减脂塑形',
    strength: '力量提升',
    maintain: '体成分重组',
  }
  return map[profile.value?.goal || 'hypertrophy'] || 'Private Tier'
})

onShow(async () => {
  isLoggedIn.value = Boolean(uni.getStorageSync('scifit_wx_token'))
  await store.fetchBootstrap()
  loginNickname.value = profile.value?.nickname || '科学训练者'
  try {
    const [ov, pls] = await Promise.all([api.getAnalyticsOverview(7), api.listPlaylists()])
    overview.value = ov
    playlists.value = pls || []
  } catch {
    // offline
  }
})

function handleHeaderTap() {
  if (!isLoggedIn.value) openLoginModal()
  else goPage('/pages/profile/index')
}

function openLoginModal() {
  loginNickname.value = profile.value?.nickname || '科学训练者'
  showLoginModal.value = true
}

async function confirmWeChatLogin() {
  if (loggingIn.value) return
  loggingIn.value = true
  try {
    let wxCode = `dev-h5-${Date.now()}`
    // #ifdef MP-WEIXIN
    wxCode = await new Promise<string>((resolve) => {
      uni.login({
        provider: 'weixin',
        success: (res) => resolve(res.code || `dev-mp-${Date.now()}`),
        fail: () => resolve(`dev-mp-${Date.now()}`),
      })
    })
    // #endif
    const res = await api.wechatLogin({
      code: wxCode,
      nickname: loginNickname.value || '科学训练者',
      avatar_url: avatarDisplayUrl.value || undefined,
    })
    uni.setStorageSync('scifit_wx_token', res.token)
    isLoggedIn.value = true
    showLoginModal.value = false
    await store.fetchBootstrap()
    uni.showToast({ title: '登录成功', icon: 'success' })
  } finally {
    loggingIn.value = false
  }
}

function logout() {
  uni.showModal({
    title: '退出登录',
    content: '确定退出当前微信账号吗？',
    success: (r) => {
      if (r.confirm) {
        uni.removeStorageSync('scifit_wx_token')
        isLoggedIn.value = false
      }
    },
  })
}

async function selectPresetAvatar(p: { id: string; glyph: string; bg: string }) {
  localAvatarPreview.value = p.id
  uni.setStorageSync('scifit_avatar_local', p.id)
  showAvatarModal.value = false
  try {
    await api.updateProfile({ avatar_url: p.id })
    await store.fetchBootstrap()
  } catch {
    // saved locally
  }
  uni.showToast({ title: '头像已切换', icon: 'success' })
}

async function uploadSelectedAvatar(filePath: string) {
  localAvatarPreview.value = filePath
  uni.setStorageSync('scifit_avatar_local', filePath)
  showAvatarModal.value = false
  try {
    const res = await api.uploadAvatar(filePath)
    if (res.avatar_url) {
      localAvatarPreview.value = res.avatar_url
      uni.setStorageSync('scifit_avatar_local', res.avatar_url)
    }
    await store.fetchBootstrap()
    uni.showToast({ title: '头像上传成功', icon: 'success' })
  } catch {
    uni.showToast({ title: '已本地切换头像', icon: 'none' })
  }
}

function onWeChatChooseAvatar(e: any) {
  const avatarPath = e?.detail?.avatarUrl
  if (avatarPath) uploadSelectedAvatar(avatarPath)
  else uni.showToast({ title: '测试号暂不支持微信原生头像，请用相册上传', icon: 'none' })
}

function chooseAvatarFromAlbum() {
  // #ifdef H5
  const input = document.createElement('input')
  input.type = 'file'
  input.accept = 'image/*'
  input.onchange = async () => {
    const file = input.files?.[0]
    if (!file) return
    const fd = new FormData()
    fd.append('file', file)
    showAvatarModal.value = false
    try {
      const resp = await fetch('/api/v1/profile/avatar', { method: 'POST', body: fd })
      const data = await resp.json()
      if (data?.avatar_url) {
        localAvatarPreview.value = data.avatar_url
        uni.setStorageSync('scifit_avatar_local', data.avatar_url)
        await store.fetchBootstrap()
        uni.showToast({ title: '头像已更新', icon: 'success' })
      }
    } catch {
      uni.showToast({ title: '上传失败', icon: 'none' })
    }
  }
  input.click()
  return
  // #endif

  uni.chooseImage({
    count: 1,
    sizeType: ['compressed'],
    sourceType: ['album', 'camera'],
    success: (res) => {
      const path = res.tempFilePaths?.[0]
      if (path) uploadSelectedAvatar(path)
    },
  })
}

function togglePlaylistMusic() {
  if (player.currentTrack) {
    player.togglePlay()
  } else {
    const def = playlists.value.find((p) => p.is_default) || playlists.value[0]
    if (def) player.playPlaylist(def, 0)
    else goPage('/pages/playlists/index')
  }
}

async function toggleHomeMode() {
  const nextEquip = isHomeMode.value ? 'commercial_gym' : 'home_dumbbell'
  await api.updateProfile({ equipment: nextEquip })
  await store.fetchBootstrap()
  uni.showToast({ title: nextEquip === 'home_dumbbell' ? '已切换居家哑铃模式' : '已切换健身房模式', icon: 'none' })
}

function goPage(url: string) {
  uni.navigateTo({ url })
}
</script>

<style scoped lang="scss">
.mine-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 28rpx;
  padding: 8rpx 4rpx 0;
}
.head-left {
  flex: 1;
}
.auth-row {
  display: flex;
  align-items: center;
  gap: 14rpx;
  margin-top: 12rpx;
}
.avatar-btn {
  width: 112rpx;
  height: 112rpx;
  border-radius: 50%;
  padding: 0;
  margin: 0;
  background: #ffffff;
  border: 1rpx solid rgba(0, 0, 0, 0.06);
  box-shadow: 0 8rpx 20rpx rgba(0, 0, 0, 0.04);
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
  overflow: visible;
}
.avatar-btn::after {
  border: none;
}
.avatar-img {
  width: 104rpx;
  height: 104rpx;
  border-radius: 50%;
}
.avatar-preset-circle {
  width: 104rpx;
  height: 104rpx;
  border-radius: 50%;
  color: #ffffff;
  font-size: 30rpx;
  font-weight: 700;
  letter-spacing: 1rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}
.wx-avatar-opt {
  background: #f5f5f7;
  color: #1d1d1f;
  border: 1rpx solid rgba(0, 0, 0, 0.06);
  border-radius: 999rpx;
  font-size: 25rpx;
  font-weight: 600;
  line-height: 76rpx;
  height: 76rpx;
}
.wx-avatar-opt::after {
  border: none;
}
.preset-grid {
  display: grid;
  grid-template-columns: repeat(6, 1fr);
  gap: 14rpx;
}
.preset-item {
  height: 82rpx;
  border-radius: 50%;
  color: #ffffff;
  font-size: 22rpx;
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: center;
}
.avatar-glyph {
  font-size: 48rpx;
  color: #86868b;
}
.cam-dot {
  position: absolute;
  right: -2rpx;
  bottom: -2rpx;
  width: 36rpx;
  height: 36rpx;
  border-radius: 50%;
  background: #2454d6;
  color: #ffffff;
  font-size: 24rpx;
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: center;
  border: 3rpx solid #f5f5f7;
}
.hero-metric-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.unit-lg {
  font-size: 28rpx;
  font-weight: 600;
  color: #86868b;
}
.linear-track {
  height: 12rpx;
  background: #e8e8ed;
  border-radius: 999rpx;
  overflow: hidden;
}
.linear-fill {
  height: 100%;
  background: #2454d6;
  border-radius: 999rpx;
}
.activity-bento {
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  min-height: 320rpx;
}
.bars-wrap {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  height: 176rpx;
  gap: 14rpx;
  padding: 6rpx 4rpx 14rpx;
}
.bar-track {
  flex: 1;
  height: 100%;
  background: #e8e8ed;
  border-radius: 999rpx;
  display: flex;
  align-items: flex-end;
  overflow: hidden;
}
.bar-fill {
  width: 100%;
  background: #2454d6;
  border-radius: 999rpx;
}
.bento-label-strong {
  font-size: 28rpx;
  font-weight: 700;
  color: #1d1d1f;
}
.switch-bento {
  height: 148rpx;
  padding: 22rpx 26rpx;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}
.switch-row {
  display: flex;
  justify-content: flex-end;
}
.ios-switch {
  width: 82rpx;
  height: 46rpx;
  border-radius: 999rpx;
  background: #e5e5ea;
  padding: 4rpx;
  box-sizing: border-box;
  display: flex;
  align-items: center;
  transition: background 0.2s;
}
.ios-switch.on {
  background: #2454d6;
  justify-content: flex-end;
}
.ios-knob {
  width: 38rpx;
  height: 38rpx;
  border-radius: 50%;
  background: #ffffff;
  box-shadow: 0 2rpx 8rpx rgba(0, 0, 0, 0.14);
}
.pass-bento {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 28rpx 30rpx;
}
.pass-right {
  display: flex;
  align-items: center;
  gap: 14rpx;
}
.pass-count {
  font-size: 32rpx;
  font-weight: 700;
  color: #2454d6;
}
.chevron {
  font-size: 36rpx;
  color: #86868b;
}
.dock-3-card {
  display: flex;
  align-items: center;
  justify-content: space-around;
  padding: 26rpx 12rpx;
}
.dock-3-item {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10rpx;
}
.dock-glyph {
  font-size: 40rpx;
  color: #1d1d1f;
  line-height: 1;
}
.dock-label {
  font-size: 23rpx;
  font-weight: 600;
  color: #1d1d1f;
}
.dock-divider {
  width: 1rpx;
  height: 56rpx;
  background: rgba(0, 0, 0, 0.06);
}
.modal-mask {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.38);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 40rpx;
  z-index: 99;
}
.modal-card {
  width: 100%;
  background: #ffffff;
  border-radius: 44rpx;
  padding: 36rpx;
}
.modal-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.close-x {
  font-size: 32rpx;
  color: #86868b;
  padding: 6rpx 12rpx;
}
.nick-input {
  background: #f5f5f7;
  border-radius: 20rpx;
  padding: 18rpx 22rpx;
  color: #1d1d1f;
  font-size: 28rpx;
}
</style>

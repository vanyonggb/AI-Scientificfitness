<template>
  <view class="mine-page">
    <!-- Top User Header: WeChat Login + Avatar Upload -->
    <view class="user-header">
      <view class="user-left" @click="handleHeaderTap">
        <view class="name-row">
          <text class="user-name">{{ isLoggedIn ? (profile?.nickname || '微信健身者') : '点击登录' }}</text>
          <text v-if="isLoggedIn" class="wx-tag">微信已登录</text>
        </view>
        <view class="user-sub">
          <text v-if="isLoggedIn">
            {{ goalLabel }} · {{ profile?.weight_kg || 72.5 }}kg · 点右侧头像可更换
          </text>
          <text v-else>微信一键授权登录，同步训练数据与运动歌单</text>
        </view>
        <view class="auth-actions">
          <view v-if="!isLoggedIn" class="wx-login-pill" @click.stop="openLoginModal">
            🟢 微信一键登录
          </view>
          <view v-else class="logout-pill" @click.stop="logout">切换 / 退出登录</view>
        </view>
      </view>

      <!-- Avatar with WeChat chooseAvatar + album upload -->
      <view class="avatar-wrap">
        <!-- #ifdef MP-WEIXIN -->
        <button class="avatar-btn" open-type="chooseAvatar" @chooseavatar="onWeChatChooseAvatar">
          <image v-if="avatarDisplayUrl" :src="avatarDisplayUrl" mode="aspectFill" class="avatar-img" />
          <text v-else class="avatar-icon">👤</text>
          <view class="cam-badge">📷</view>
        </button>
        <!-- #endif -->
        <!-- #ifndef MP-WEIXIN -->
        <view class="avatar-btn" @click="chooseAvatarFromAlbum">
          <image v-if="avatarDisplayUrl" :src="avatarDisplayUrl" mode="aspectFill" class="avatar-img" />
          <text v-else class="avatar-icon">👤</text>
          <view class="cam-badge">📷</view>
        </view>
        <!-- #endif -->
      </view>
    </view>

    <!-- 2-Column Stat Cards -->
    <view class="stat-grid">
      <view class="stat-card" @click="goPage('/pages/analytics/index')">
        <view class="stat-label-row">
          <text class="stat-icon">🏋️</text>
          <text class="stat-label">近7天训练</text>
        </view>
        <view class="stat-num">{{ overview?.session_count ?? 0 }}</view>
      </view>
      <view class="stat-card" @click="goPage('/pages/playlists/index')">
        <view class="stat-label-row">
          <text class="stat-icon">🎵</text>
          <text class="stat-label">运动歌单</text>
        </view>
        <view class="stat-num">{{ playlists.length }}</view>
      </view>
    </view>

    <!-- Middle Task / Workout Playlist Quick Strip -->
    <view class="card">
      <view class="medal-head">
        今日科学目标 · {{ profile?.nutrition?.target_calories || 2185 }} kcal ｜ 默认歌单：{{ defaultPlaylist?.title || '未设置' }}
      </view>
      <view class="pending-box">
        <view class="pending-left">
          <view class="medal-badge">🏅</view>
          <view>
            <view class="pending-title">今日待完成训练</view>
            <view class="pending-sub">
              <text class="mint-num">{{ activePlan?.days_per_week || 4 }}</text> 练/周 · {{ activePlan?.scene === 'home' ? '居家模式' : '健身房模式' }}
            </view>
          </view>
        </view>
        <view class="mint-outline-btn" @click="goPlans">去完赛</view>
      </view>
    </view>

    <!-- Bottom 4-Column Icon Grid Card (Includes 🎵 运动歌单) -->
    <view class="card grid-card">
      <view class="menu-grid">
        <view
          v-for="m in menuItems"
          :key="m.title"
          class="menu-item"
          @click="goPage(m.url)"
        >
          <view class="menu-icon" :style="{ color: m.color }">{{ m.icon }}</view>
          <text class="menu-label">{{ m.title }}</text>
        </view>
      </view>
    </view>

    <!-- WeChat Login Authorization Modal -->
    <view v-if="showLoginModal" class="modal-mask" @click.self="showLoginModal = false">
      <view class="modal-card">
        <view class="modal-head">
          <text class="modal-title">微信授权登录 SciFit</text>
          <text class="close-x" @click="showLoginModal = false">✕</text>
        </view>
        <view class="sub-text" style="margin-bottom: 20rpx;">
          登录后可云端同步你的训练日志、PR 突破记录、身体档案与专属运动歌单。
        </view>
        <view class="field-box">
          <text class="field-label">微信昵称</text>
          <input
            v-model="loginNickname"
            type="nickname"
            placeholder="请输入或自动获取微信昵称"
            class="nick-input"
          />
        </view>
        <view style="margin-top: 24rpx;">
          <van-button type="primary" block round color="#07C160" :loading="loggingIn" @click="confirmWeChatLogin">
            微信一键授权登录
          </van-button>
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

const store = useFitnessStore()
const profile = computed(() => store.profile)
const activePlan = computed(() => store.activePlan)
const overview = ref<any>(null)
const playlists = ref<any[]>([])

const isLoggedIn = ref<boolean>(Boolean(uni.getStorageSync('scifit_wx_token')))
const showLoginModal = ref(false)
const loggingIn = ref(false)
const loginNickname = ref('')
const localAvatarPreview = ref<string>(uni.getStorageSync('scifit_avatar_local') || '')

const avatarDisplayUrl = computed(() => localAvatarPreview.value || profile.value?.avatar_url || '')
const defaultPlaylist = computed(() => playlists.value.find((p) => p.is_default) || playlists.value[0] || null)

const goalLabel = computed(() => {
  const map: Record<string, string> = {
    hypertrophy: '科学增肌',
    fat_loss: '减脂塑形',
    strength: '力量提升',
    maintain: '体成分重组',
  }
  return map[profile.value?.goal || 'hypertrophy'] || '科学健身'
})

const menuItems = [
  { title: '运动歌单', icon: '🎵', color: '#EC4899', url: '/pages/playlists/index' },
  { title: '数据看板', icon: '📊', color: '#F97316', url: '/pages/analytics/index' },
  { title: '奖牌挑战', icon: '🏅', color: '#EAB308', url: '/pages/community/index' },
  { title: '身体档案', icon: '🧬', color: '#10B981', url: '/pages/profile/index' },
  { title: '身体周报', icon: '🩺', color: '#3B82F6', url: '/pages/health-report/index' },
  { title: '饮食分析', icon: '🥗', color: '#8B5CF6', url: '/pages/food-vision/index' },
  { title: '动作纠错', icon: '🎥', color: '#6366F1', url: '/pages/form-check/index' },
  { title: '装备会员', icon: '🛒', color: '#06B6D4', url: '/pages/commerce/index' },
]

onShow(async () => {
  isLoggedIn.value = Boolean(uni.getStorageSync('scifit_wx_token'))
  await store.fetchBootstrap()
  loginNickname.value = profile.value?.nickname || '微信健身者'
  try {
    const [ov, pls] = await Promise.all([api.getAnalyticsOverview(7), api.listPlaylists()])
    overview.value = ov
    playlists.value = pls || []
  } catch {
    // offline
  }
})

function handleHeaderTap() {
  if (!isLoggedIn.value) {
    openLoginModal()
  } else {
    goPage('/pages/profile/index')
  }
}

function openLoginModal() {
  loginNickname.value = profile.value?.nickname || '科学健身者'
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
      nickname: loginNickname.value || '微信健身者',
      avatar_url: avatarDisplayUrl.value || undefined,
    })
    uni.setStorageSync('scifit_wx_token', res.token)
    isLoggedIn.value = true
    showLoginModal.value = false
    await store.fetchBootstrap()
    uni.showToast({ title: '微信登录成功', icon: 'success' })
  } catch {
    uni.showToast({ title: '登录失败，请检查后端服务', icon: 'none' })
  } finally {
    loggingIn.value = false
  }
}

function logout() {
  uni.showModal({
    title: '退出微信登录',
    content: '确定要退出当前微信登录状态吗？',
    success: (r) => {
      if (r.confirm) {
        uni.removeStorageSync('scifit_wx_token')
        isLoggedIn.value = false
        uni.showToast({ title: '已退出登录', icon: 'none' })
      }
    },
  })
}

async function uploadSelectedAvatar(filePath: string) {
  localAvatarPreview.value = filePath
  uni.setStorageSync('scifit_avatar_local', filePath)
  try {
    const res = await api.uploadAvatar(filePath)
    if (res.avatar_url) {
      localAvatarPreview.value = res.avatar_url
      uni.setStorageSync('scifit_avatar_local', res.avatar_url)
    }
    await store.fetchBootstrap()
    uni.showToast({ title: '头像上传成功', icon: 'success' })
  } catch {
    uni.showToast({ title: '已本地预览，后端上传失败', icon: 'none' })
  }
}

function onWeChatChooseAvatar(e: any) {
  const avatarPath = e?.detail?.avatarUrl
  if (avatarPath) {
    uploadSelectedAvatar(avatarPath)
  } else {
    chooseAvatarFromAlbum()
  }
}

function chooseAvatarFromAlbum() {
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

function goPage(url: string) {
  uni.navigateTo({ url })
}

function goPlans() {
  uni.switchTab({ url: '/pages/plans/index' })
}
</script>

<style scoped lang="scss">
.mine-page {
  min-height: 100vh;
  background: #f5f7fa;
  padding: 28rpx 28rpx 120rpx;
  box-sizing: border-box;
}
.user-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20rpx 8rpx 32rpx;
  gap: 20rpx;
}
.user-left {
  flex: 1;
}
.name-row {
  display: flex;
  align-items: center;
  gap: 12rpx;
}
.user-name {
  font-size: 44rpx;
  font-weight: 800;
  color: #111827;
}
.wx-tag {
  font-size: 20rpx;
  padding: 4rpx 14rpx;
  border-radius: 999rpx;
  background: #ecfdf5;
  color: #07c160;
  font-weight: 700;
}
.user-sub {
  font-size: 23rpx;
  color: #6b7280;
  margin-top: 8rpx;
}
.auth-actions {
  margin-top: 14rpx;
}
.wx-login-pill {
  display: inline-block;
  background: #07c160;
  color: #ffffff;
  font-size: 23rpx;
  font-weight: 600;
  padding: 8rpx 22rpx;
  border-radius: 999rpx;
}
.logout-pill {
  display: inline-block;
  background: #ffffff;
  color: #6b7280;
  border: 1px solid #e5e7eb;
  font-size: 22rpx;
  padding: 6rpx 18rpx;
  border-radius: 999rpx;
}
.avatar-wrap {
  position: relative;
}
.avatar-btn {
  width: 124rpx;
  height: 124rpx;
  border-radius: 50%;
  padding: 0;
  margin: 0;
  background: #ffffff;
  border: 4rpx solid #ffffff;
  box-shadow: 0 6rpx 20rpx rgba(15, 23, 42, 0.08);
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: visible;
  position: relative;
}
.avatar-btn::after {
  border: none;
}
.avatar-img {
  width: 116rpx;
  height: 116rpx;
  border-radius: 50%;
}
.avatar-icon {
  font-size: 56rpx;
  opacity: 0.45;
}
.cam-badge {
  position: absolute;
  right: -4rpx;
  bottom: -4rpx;
  width: 40rpx;
  height: 40rpx;
  border-radius: 50%;
  background: #6c5ce7;
  color: #ffffff;
  font-size: 20rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  border: 3rpx solid #ffffff;
}
.stat-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20rpx;
  margin-bottom: 24rpx;
}
.stat-card {
  background: #ffffff;
  border-radius: 26rpx;
  padding: 28rpx 20rpx;
  text-align: center;
  box-shadow: 0 8rpx 24rpx rgba(15, 23, 42, 0.04);
}
.stat-label-row {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 8rpx;
  margin-bottom: 12rpx;
}
.stat-icon {
  font-size: 26rpx;
}
.stat-label {
  font-size: 26rpx;
  font-weight: 600;
  color: #374151;
}
.stat-num {
  font-size: 48rpx;
  font-weight: 800;
  color: #111827;
}
.medal-head {
  font-size: 24rpx;
  font-weight: 600;
  color: #374151;
  margin-bottom: 18rpx;
}
.pending-box {
  background: #f7f8fa;
  border-radius: 22rpx;
  padding: 22rpx 24rpx;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.pending-left {
  display: flex;
  align-items: center;
  gap: 18rpx;
}
.medal-badge {
  width: 76rpx;
  height: 76rpx;
  border-radius: 18rpx;
  background: #ede9fe;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 38rpx;
}
.pending-title {
  font-size: 28rpx;
  font-weight: 700;
  color: #1f2937;
}
.pending-sub {
  font-size: 23rpx;
  color: #6b7280;
  margin-top: 4rpx;
}
.mint-num {
  color: #10b981;
  font-weight: 700;
}
.mint-outline-btn {
  padding: 10rpx 28rpx;
  border-radius: 999rpx;
  border: 2rpx solid #10b981;
  color: #10b981;
  font-size: 24rpx;
  font-weight: 600;
  background: #ffffff;
}
.grid-card {
  padding: 36rpx 16rpx 24rpx;
}
.menu-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  row-gap: 36rpx;
}
.menu-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10rpx;
}
.menu-icon {
  font-size: 46rpx;
  line-height: 1;
}
.menu-label {
  font-size: 24rpx;
  color: #374151;
  font-weight: 500;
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
  border-radius: 28rpx;
  padding: 32rpx;
}
.modal-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12rpx;
}
.modal-title {
  font-size: 34rpx;
  font-weight: 800;
  color: #111827;
}
.close-x {
  font-size: 32rpx;
  color: #9ca3af;
  padding: 6rpx 12rpx;
}
.field-label {
  display: block;
  font-size: 24rpx;
  color: #6b7280;
  margin-bottom: 10rpx;
}
.nick-input {
  background: #f3f4f6;
  border-radius: 16rpx;
  padding: 18rpx 22rpx;
  color: #111827;
  font-size: 28rpx;
}
</style>

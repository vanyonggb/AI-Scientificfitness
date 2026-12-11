<template>
  <view class="mine-page">
    <!-- Top User Header (Matches Reference Screenshot 2) -->
    <view class="user-header" @click="goPage('/pages/profile/index')">
      <view>
        <view class="user-name">{{ profile?.nickname || '点击登录' }}</view>
        <view class="user-sub">
          {{ goalLabel }} · 体重 {{ profile?.weight_kg || 72.5 }}kg · 点击完善身体档案
        </view>
      </view>
      <view class="avatar-circle">
        <text class="avatar-icon">👤</text>
      </view>
    </view>

    <!-- 2-Column Stat Cards (Orders/Coupons style -> Weekly Workouts & Target Kcal) -->
    <view class="stat-grid">
      <view class="stat-card" @click="goPage('/pages/analytics/index')">
        <view class="stat-label-row">
          <text class="stat-icon">🏋️</text>
          <text class="stat-label">近7天训练</text>
        </view>
        <view class="stat-num">{{ overview?.session_count ?? 0 }}</view>
      </view>
      <view class="stat-card" @click="goPage('/pages/analytics/index')">
        <view class="stat-label-row">
          <text class="stat-icon">🏆</text>
          <text class="stat-label">PR 突破</text>
        </view>
        <view class="stat-num">{{ overview?.pr_count ?? 0 }}</view>
      </view>
    </view>

    <!-- Middle Task / Medal Progress Card (Exact Reference Layout) -->
    <view class="card">
      <view class="medal-head">已解锁科学目标 · 每日 {{ profile?.nutrition?.target_calories || 2185 }} kcal</view>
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

    <!-- Bottom 4-Column Icon Grid Card (Exact Reference Layout) -->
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
  { title: '数据看板', icon: '📊', color: '#F97316', url: '/pages/analytics/index' },
  { title: '奖牌挑战', icon: '🏅', color: '#EAB308', url: '/pages/community/index' },
  { title: '身体档案', icon: '🧬', color: '#10B981', url: '/pages/profile/index' },
  { title: '身体周报', icon: '🩺', color: '#3B82F6', url: '/pages/health-report/index' },
  { title: '饮食分析', icon: '🥗', color: '#8B5CF6', url: '/pages/food-vision/index' },
  { title: '动作纠错', icon: '🎥', color: '#6366F1', url: '/pages/form-check/index' },
  { title: '装备会员', icon: '🛒', color: '#EC4899', url: '/pages/commerce/index' },
  { title: 'AI 计划链', icon: '📋', color: '#06B6D4', url: '/pages/plan-gen/index' },
]

onShow(async () => {
  store.fetchBootstrap()
  try {
    overview.value = await api.getAnalyticsOverview(7)
  } catch {
    // offline
  }
})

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
  padding: 20rpx 8rpx 36rpx;
}
.user-name {
  font-size: 46rpx;
  font-weight: 800;
  color: #111827;
}
.user-sub {
  font-size: 24rpx;
  color: #6b7280;
  margin-top: 8rpx;
}
.avatar-circle {
  width: 120rpx;
  height: 120rpx;
  border-radius: 50%;
  background: #ffffff;
  border: 4rpx solid #ffffff;
  box-shadow: 0 6rpx 20rpx rgba(15, 23, 42, 0.06);
  display: flex;
  align-items: center;
  justify-content: center;
}
.avatar-icon {
  font-size: 56rpx;
  opacity: 0.45;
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
  font-size: 26rpx;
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
</style>

<template>
  <view class="page-wrap">
    <!-- Apple-style Editorial Header -->
    <view class="top-head">
      <view>
        <view class="page-heading">SciFit</view>
        <view class="micro-label">循证科学健身 · {{ greetingDate }}</view>
      </view>
      <view class="status-dot-pill" @click="goTab('/pages/coach/index')">
        <view class="blue-dot" />
        <text>AI 就绪</text>
      </view>
    </view>

    <!-- Bento Box Grid (2-Column Master Layout) -->
    <view class="bento-grid">
      <!-- 1. Hero Focus Card (Span 2) — Matches Left Phone Hero -->
      <view class="bento-card span-2 hero-bento" @click="startTodayWorkout">
        <view class="hero-top-row">
          <text class="micro-label">{{ activePlan?.scene === 'home' ? 'HOME TRAINING' : 'GYM PROTOCOL' }}</text>
          <text class="badge">CONNECTED</text>
        </view>
        <view class="hero-session-title">{{ nextDay?.title || 'Day 1 上肢力量 A' }}</view>
        <view class="micro-label" style="margin-bottom: 24rpx;">
          {{ activePlan?.name || '经典上下肢 4 日科学增肌' }} · 共 {{ nextDay?.exercises?.length || 4 }} 个核心动作
        </view>
        <view class="hero-footer">
          <view class="hero-meta-pair">
            <text class="hero-small-val">{{ activePlan?.days_per_week || 4 }}d/wk</text>
            <text class="micro-label">科学分化频率</text>
          </view>
          <view class="start-cta">开始今日训练 →</view>
        </view>
      </view>

      <!-- 2. Left 1x1 KPI Square — Huge Number + Micro Label (Matches "24°C Climate") -->
      <view class="bento-card square-kpi" @click="goPage('/pages/food-vision/index')">
        <view class="kpi-top-right">
          <text class="mono-icon">kcal</text>
        </view>
        <view class="kpi-bottom">
          <view class="metric-num">{{ profile?.nutrition?.target_calories || 2185 }}</view>
          <view class="micro-label">今日热量目标</view>
        </view>
      </view>

      <!-- 3. Right 1x1 Ring KPI Square — Pure CSS Ring + Huge Number (Matches "98% Air Quality") -->
      <view class="bento-card square-kpi" @click="goPage('/pages/health-report/index')">
        <view class="kpi-top-right">
          <view class="ring-gauge" :style="{ background: readinessRingBg }">
            <view class="ring-hole" />
          </view>
        </view>
        <view class="kpi-bottom">
          <view class="metric-num">{{ readinessPct }}%</view>
          <view class="micro-label">身体恢复指数</view>
        </view>
      </view>

      <!-- 4. Left Tall Card (Row Span 2) — Activity Vertical Bar Chart (Matches Right Phone "Activity") -->
      <view class="bento-card row-span-2 activity-card" @click="goPage('/pages/analytics/index')">
        <view class="bars-wrap">
          <view v-for="(bar, idx) in weeklyBars" :key="idx" class="bar-track">
            <view class="bar-fill" :style="{ height: bar + '%' }" />
          </view>
        </view>
        <view>
          <view class="activity-num">{{ overview?.total_volume_kg ?? 0 }}<text class="unit-sm"> kg</text></view>
          <view class="micro-label">Activity · 周容量</view>
        </view>
      </view>

      <!-- 5. Right Top Compact Bento — AI Coach -->
      <view class="bento-card compact-card" @click="goTab('/pages/coach/index')">
        <view class="compact-top">
          <text class="badge-soft">RAG Agent</text>
          <text class="chevron">›</text>
        </view>
        <view>
          <view class="compact-title">AI 科学教练</view>
          <view class="micro-label">循证问答 · 调计划</view>
        </view>
      </view>

      <!-- 6. Right Bottom Compact Bento — Prompt Chaining Plan Generator -->
      <view class="bento-card compact-card" @click="goPage('/pages/plan-gen/index')">
        <view class="compact-top">
          <text class="badge-soft">4-Step</text>
          <text class="chevron">›</text>
        </view>
        <view>
          <view class="compact-title">智能计划链</view>
          <view class="micro-label">定制周期 · 缺席重排</view>
        </view>
      </view>

      <!-- 7. Span 2: 3-Column Utility Dock (Matches "Lights | Lock | Valet") -->
      <view class="bento-card span-2 dock-3-card">
        <view class="dock-3-item" @click="goPage('/pages/food-vision/index')">
          <view class="dock-glyph">◔</view>
          <text class="dock-label">拍照算热量</text>
        </view>
        <view class="dock-divider" />
        <view class="dock-3-item" @click="goPage('/pages/running-coach/index')">
          <view class="dock-glyph">◎</view>
          <text class="dock-label">语音陪跑</text>
        </view>
        <view class="dock-divider" />
        <view class="dock-3-item" @click="goPage('/pages/form-check/index')">
          <view class="dock-glyph">◈</view>
          <text class="dock-label">动作纠错</text>
        </view>
      </view>

      <!-- 8. Span 2: Horizontal Pass Row (Matches "Member Pass · Tap to present QR >") -->
      <view class="bento-card span-2 pass-card" @click="goPage('/pages/playlists/index')">
        <view>
          <view class="pass-title">运动歌单 & 线上挑战赛</view>
          <view class="micro-label">内置音频播放 · 180BPM 步频与 21 天挑战</view>
        </view>
        <view class="pass-right">
          <text class="badge-soft" @click.stop="goPage('/pages/community/index')">挑战赛</text>
          <text class="chevron-lg">›</text>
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
const nextDay = computed(() => activePlan.value?.days?.[0] || null)
const overview = ref<any>(null)
const readinessPct = ref(92)

const greetingDate = computed(() => {
  const d = new Date()
  return `${d.getMonth() + 1}月${d.getDate()}日`
})

const readinessRingBg = computed(
  () => `conic-gradient(#2454d6 0% ${readinessPct.value}%, #e8e8ed ${readinessPct.value}% 100%)`
)

const weeklyBars = computed(() => {
  const vols = overview.value?.muscle_volume || []
  if (vols.length >= 6) {
    return vols.slice(0, 6).map((m: any) => Math.max(18, Math.min(95, Math.round((m.effective_sets / Math.max(m.mav, 1)) * 100))))
  }
  return [42, 68, 86, 52, 74, 92]
})

onShow(async () => {
  store.fetchBootstrap()
  try {
    const [ov, rep] = await Promise.all([
      api.getAnalyticsOverview(7),
      api.generateWeeklyHealthReport({ avg_hr: 75, max_hr: 160, avg_sleep_hours: 6.5, avg_steps: 8000 }),
    ])
    overview.value = ov
    if (rep?.fatigue_index !== undefined) {
      readinessPct.value = Math.max(20, Math.min(99, 100 - Math.round(rep.fatigue_index * 0.45)))
    }
  } catch {
    // offline
  }
})

function startTodayWorkout() {
  if (!nextDay.value) {
    uni.switchTab({ url: '/pages/plans/index' })
    return
  }
  store.setActiveDayForWorkout(nextDay.value)
  uni.navigateTo({ url: '/pages/workout/index' })
}

function goPage(url: string) {
  uni.navigateTo({ url })
}

function goTab(url: string) {
  uni.switchTab({ url })
}
</script>

<style scoped lang="scss">
.top-head {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  margin-bottom: 28rpx;
  padding: 8rpx 4rpx 0;
}
.status-dot-pill {
  display: inline-flex;
  align-items: center;
  gap: 10rpx;
  background: #ffffff;
  border: 1rpx solid rgba(0, 0, 0, 0.04);
  box-shadow: 0 4rpx 14rpx rgba(0, 0, 0, 0.03);
  padding: 10rpx 20rpx;
  border-radius: 999rpx;
  font-size: 22rpx;
  font-weight: 600;
  color: #1d1d1f;
}
.blue-dot {
  width: 12rpx;
  height: 12rpx;
  border-radius: 50%;
  background: #2454d6;
}
.hero-bento {
  background: linear-gradient(180deg, #ffffff 0%, #f9fafc 100%);
  padding: 32rpx;
}
.hero-top-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16rpx;
}
.hero-session-title {
  font-size: 40rpx;
  font-weight: 700;
  color: #1d1d1f;
  letter-spacing: -0.6rpx;
  margin-bottom: 8rpx;
}
.hero-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 20rpx;
  border-top: 1rpx solid rgba(0, 0, 0, 0.05);
}
.hero-meta-pair {
  display: flex;
  flex-direction: column;
}
.hero-small-val {
  font-size: 30rpx;
  font-weight: 700;
  color: #1d1d1f;
}
.start-cta {
  background: #1d1d1f;
  color: #ffffff;
  font-size: 24rpx;
  font-weight: 600;
  padding: 16rpx 30rpx;
  border-radius: 999rpx;
}
.square-kpi {
  height: 270rpx;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}
.kpi-top-right {
  display: flex;
  justify-content: flex-end;
}
.mono-icon {
  font-size: 22rpx;
  font-weight: 600;
  color: #86868b;
  background: #f5f5f7;
  padding: 6rpx 16rpx;
  border-radius: 999rpx;
}
.ring-gauge {
  width: 68rpx;
  height: 68rpx;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
}
.ring-hole {
  width: 50rpx;
  height: 50rpx;
  border-radius: 50%;
  background: #ffffff;
}
.activity-card {
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  min-height: 316rpx;
}
.bars-wrap {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  height: 170rpx;
  padding: 8rpx 6rpx 16rpx;
  gap: 14rpx;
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
.activity-num {
  font-size: 38rpx;
  font-weight: 700;
  color: #1d1d1f;
  letter-spacing: -0.8rpx;
  font-variant-numeric: tabular-nums;
}
.unit-sm {
  font-size: 22rpx;
  font-weight: 500;
  color: #86868b;
}
.compact-card {
  height: 146rpx;
  padding: 22rpx 24rpx;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}
.compact-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.compact-title {
  font-size: 28rpx;
  font-weight: 700;
  color: #1d1d1f;
}
.chevron {
  font-size: 30rpx;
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
.pass-card {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 28rpx 30rpx;
}
.pass-title {
  font-size: 29rpx;
  font-weight: 700;
  color: #1d1d1f;
  margin-bottom: 4rpx;
}
.pass-right {
  display: flex;
  align-items: center;
  gap: 14rpx;
}
.chevron-lg {
  font-size: 36rpx;
  color: #86868b;
}
</style>

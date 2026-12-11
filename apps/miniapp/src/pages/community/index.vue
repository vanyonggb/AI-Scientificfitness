<template>
  <view class="page-wrap">
    <!-- Online Running Challenges -->
    <view class="card">
      <view class="card-title">6. 线上跑步打卡挑战赛</view>
      <view v-for="c in challenges" :key="c.id" class="chal-card">
        <view class="chal-title">{{ c.title }}</view>
        <view class="row-between" style="margin: 10rpx 0;">
          <text class="badge">{{ c.badge }}</text>
          <text class="sub-text">{{ c.participants }} 人已报名</text>
        </view>
        <view class="sub-text" style="line-height: 1.6; margin-bottom: 14rpx;">{{ c.rules }}</view>
        <view
          :class="joinedIds.includes(c.id) ? 'btn-secondary' : 'btn-primary'"
          style="padding: 12rpx 20rpx; font-size: 25rpx;"
          @click="toggleJoin(c.id)"
        >
          {{ joinedIds.includes(c.id) ? '✓ 已报名，去打卡' : '一键免费报名挑战' }}
        </view>
      </view>
    </view>

    <!-- 5 Styles UGC Copy Generator -->
    <view class="card">
      <view class="card-title">✨ 一键生成朋友圈打卡文案（5 种风格）</view>
      <view v-for="(cap, idx) in captions" :key="idx" class="cap-box">
        <view class="row-between" style="margin-bottom: 8rpx;">
          <text class="badge">{{ cap.style }}</text>
          <text class="copy-btn" @click="copyText(cap.text)">复制文案</text>
        </view>
        <text class="cap-text">{{ cap.text }}</text>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { api } from '@/api/client'

const challenges = ref<any[]>([])
const captions = ref<any[]>([])
const joinedIds = ref<string[]>([])

async function load() {
  const [cRes, uRes] = await Promise.all([
    api.listChallenges(),
    api.generateUgcCopy({ distance_km: 5.0, pace: "6'15\"", avg_hr: 146 }),
  ])
  challenges.value = cRes.challenges || []
  captions.value = uRes.captions || []
}

function toggleJoin(id: string) {
  if (joinedIds.value.includes(id)) return
  joinedIds.value.push(id)
  uni.showToast({ title: '报名成功！祝你完赛拿勋章', icon: 'success' })
}

function copyText(text: string) {
  uni.setClipboardData({
    data: text,
    success: () => uni.showToast({ title: '文案已复制，快去发朋友圈吧', icon: 'none' }),
  })
}

load()
</script>

<style scoped lang="scss">
.chal-card { background: #0f172a; border-radius: 16rpx; padding: 20rpx; margin-bottom: 18rpx; }
.chal-title { font-weight: 700; color: #f8fafc; font-size: 28rpx; line-height: 1.5; }
.row-between { display: flex; justify-content: space-between; align-items: center; }
.cap-box { background: #0f172a; border-radius: 14rpx; padding: 18rpx; margin-bottom: 14rpx; }
.cap-text { color: #e2e8f0; font-size: 26rpx; line-height: 1.6; }
.copy-btn { color: #38bdf8; font-size: 24rpx; font-weight: 600; }
</style>

<template>
  <view class="page-wrap">
    <!-- Module 7: Intelligent Gear Advisor -->
    <view class="card">
      <view class="card-title">7. AI 智能装备导购（运动科学推荐）</view>
      <view class="field"><text class="label">近期运动习惯</text><input v-model="habits" class="inp" /></view>
      <view class="field"><text class="label">身体反馈 / 不适部位</text><input v-model="discomfort" class="inp" /></view>
      <view style="margin-top: 14rpx;">
        <view class="btn-primary" @click="fetchGear">生成朋友式科学装备建议</view>
      </view>
    </view>

    <view v-if="gearRes" class="card">
      <view class="card-title">💬 AI 装备顾问私聊建议</view>
      <text class="pitch-text">{{ cleanMd(gearRes.pitch) }}</text>

      <view v-for="p in gearRes.recommended_products" :key="p.id" class="prod-card">
        <view class="row-between">
          <text class="prod-name">{{ p.name }}</text>
          <text class="prod-price">¥{{ p.price }}</text>
        </view>
        <view class="sub-text" style="margin: 8rpx 0 12rpx;">{{ p.highlight }}</view>
        <view class="row-between">
          <text class="sub-text">链接占位：{{ p.url }}</text>
          <view class="buy-pill" @click="mockBuy(p.name)">立即查看</view>
        </view>
      </view>
    </view>

    <!-- Module 8: Contextual AI Membership Popups -->
    <view class="card">
      <view class="card-title">8. AI 会员场景化转化弹窗（3 大高转化场景）</view>
      <view class="sub-text" style="margin-bottom: 16rpx;">点击下方任意场景，实时预览针对免费用户的转化弹窗效果</view>
      <view v-for="sc in scenes" :key="sc.scene" class="scene-bento-row" @click="openPopup(sc)">
        <view>
          <view class="scene-bento-title">{{ sc.trigger_label }}</view>
          <view class="sub-text">{{ sc.badge }}</view>
        </view>
        <text class="badge-soft">预览 ›</text>
      </view>
    </view>

    <!-- Membership Conversion Modal -->
    <view v-if="activePopup" class="modal-mask" @click.self="activePopup = null">
      <view class="modal-card">
        <view class="row-between">
          <text class="badge">{{ activePopup.badge }}</text>
          <text class="close-x" @click="activePopup = null">✕</text>
        </view>
        <view class="modal-title">{{ activePopup.title }}</view>
        <view v-for="(b, i) in activePopup.benefits" :key="i" class="benefit-row">
          ✓ {{ b }}
        </view>
        <view class="btn-primary" style="margin-top: 24rpx;" @click="mockSubscribe(activePopup.cta_text)">
          {{ activePopup.cta_text }}
        </view>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { api } from '@/api/client'

const habits = ref('每周 3 次居家 HIIT，2 次瑜伽')
const discomfort = ref('最近膝盖有点不适')
const gearRes = ref<any>(null)
const scenes = ref<any[]>([])
const activePopup = ref<any>(null)

function cleanMd(s: string) {
  return (s || '').replace(/\*\*(.*?)\*\*/g, '$1')
}

async function fetchGear() {
  gearRes.value = await api.recommendGear({ recent_habits: habits.value, discomfort: discomfort.value })
}

async function loadScenes() {
  const res = await api.getMembershipScenes()
  scenes.value = res.scenes || []
}

function openPopup(sc: any) {
  activePopup.value = sc
}

function mockBuy(name: string) {
  uni.showToast({ title: `已跳转商品详情：${name}`, icon: 'none' })
}

function mockSubscribe(cta: string) {
  activePopup.value = null
  uni.showToast({ title: `触发订阅转化：${cta}`, icon: 'success' })
}

fetchGear()
loadScenes()
</script>

<style scoped lang="scss">
.field { margin-bottom: 14rpx; }
.label { display: block; font-size: 22rpx; color: #94a3b8; margin-bottom: 8rpx; }
.inp { background: #f5f5f7; border: 1rpx solid rgba(0,0,0,0.06); border-radius: 20rpx; padding: 14rpx 18rpx; color: #1d1d1f; }
.pitch-text { white-space: pre-wrap; color: #1d1d1f; font-size: 26rpx; line-height: 1.65; display: block; margin-bottom: 18rpx; }
.prod-card { background: #f5f5f7; border: 1rpx solid rgba(0,0,0,0.04); border-radius: 24rpx; padding: 20rpx; margin-bottom: 14rpx; }
.row-between { display: flex; justify-content: space-between; align-items: center; }
.prod-name { font-weight: 700; color: #1d1d1f; font-size: 27rpx; }
.prod-price { font-weight: 800; color: #2454d6; font-size: 30rpx; }
.buy-pill { background: #2454d6; color: #fff; padding: 8rpx 22rpx; border-radius: 999rpx; font-size: 23rpx; font-weight: 600; }
.scene-bento-row { display: flex; justify-content: space-between; align-items: center; padding: 20rpx 0; border-top: 1rpx solid rgba(0,0,0,0.05); }
.scene-bento-title { font-weight: 700; color: #1d1d1f; font-size: 26rpx; margin-bottom: 4rpx; }
.scene-list { display: flex; flex-direction: column; gap: 14rpx; }
.scene-btn { background: #0f172a; border-radius: 16rpx; padding: 18rpx 20rpx; display: flex; align-items: center; justify-content: space-between; gap: 12rpx; }
.scene-label { flex: 1; font-weight: 600; color: #f1f5f9; font-size: 25rpx; }
.modal-mask { position: fixed; inset: 0; background: rgba(0,0,0,0.72); display: flex; align-items: center; justify-content: center; padding: 40rpx; z-index: 99; }
.modal-card { width: 100%; background: linear-gradient(155deg, #16233b, #0f172a); border: 1px solid #10b981; border-radius: 26rpx; padding: 32rpx; }
.close-x { font-size: 34rpx; color: #94a3b8; padding: 6rpx 12rpx; }
.modal-title { font-size: 34rpx; font-weight: 800; color: #ffffff; margin: 18rpx 0 16rpx; line-height: 1.4; }
.benefit-row { color: #cbd5e1; font-size: 26rpx; line-height: 1.6; margin-bottom: 10rpx; }
</style>

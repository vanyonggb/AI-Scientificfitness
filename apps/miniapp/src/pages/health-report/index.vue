<template>
  <view class="page-wrap">
    <view class="card">
      <view class="card-title">2. 多源健康数据聚合（手表 + 力量日志）</view>
      <view class="form-row">
        <view class="field"><text class="label">日均心率(bpm)</text><input v-model.number="form.avg_hr" type="number" class="inp" /></view>
        <view class="field"><text class="label">峰值心率(bpm)</text><input v-model.number="form.max_hr" type="number" class="inp" /></view>
      </view>
      <view class="form-row">
        <view class="field"><text class="label">日均睡眠(小时)</text><input v-model.number="form.avg_sleep_hours" type="digit" class="inp" /></view>
        <view class="field"><text class="label">日均步数</text><input v-model.number="form.avg_steps" type="number" class="inp" /></view>
        <view class="field"><text class="label">力量训练(次)</text><input v-model.number="form.strength_sessions" type="number" class="inp" /></view>
      </view>
      <view class="btn-primary" @click="generate">生成《用户身体状态周报》</view>
    </view>

    <view v-if="report" class="card">
      <view class="row-between">
        <text class="card-title">{{ report.report_title }}</text>
        <text class="badge">{{ report.fatigue_level }}</text>
      </view>
      <view class="gauge-box">
        <text class="gauge-num">{{ report.fatigue_index }}</text>
        <text class="sub-text"> / 100 综合疲劳指数</text>
      </view>
      <view class="bar-bg">
        <view class="bar-fill" :style="{ width: report.fatigue_index + '%' }" />
      </view>
      <view class="insight">{{ report.core_insight }}</view>
    </view>

    <view v-if="report" class="card">
      <view class="card-title">🔋 科学恢复建议（未来 72 小时）</view>
      <view v-for="(adv, i) in report.recovery_advice" :key="i" class="adv-item">
        {{ i + 1 }}. {{ adv }}
      </view>
    </view>

    <view v-if="report" class="card">
      <view class="card-title">🏋️ 下周运动强度与负荷建议</view>
      <view class="adv-item">• 力量训练：{{ report.next_week_plan.strength_guidance }}</view>
      <view class="adv-item">• 有氧与步数：{{ report.next_week_plan.cardio_and_neat }}</view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { reactive, ref } from 'vue'
import { api } from '@/api/client'

const form = reactive({
  avg_hr: 75,
  max_hr: 160,
  avg_sleep_hours: 6.5,
  avg_steps: 8000,
  strength_sessions: 3,
})
const report = ref<any>(null)

async function generate() {
  report.value = await api.generateWeeklyHealthReport(form)
}
generate()
</script>

<style scoped lang="scss">
.form-row { display: flex; gap: 12rpx; margin-bottom: 16rpx; }
.field { flex: 1; }
.label { display: block; font-size: 22rpx; color: #94a3b8; margin-bottom: 8rpx; }
.inp { background: #0f172a; border: 1px solid rgba(148,163,184,0.25); border-radius: 12rpx; padding: 12rpx 14rpx; color: #fff; }
.row-between { display: flex; justify-content: space-between; align-items: center; }
.gauge-box { margin: 16rpx 0 12rpx; }
.gauge-num { font-size: 56rpx; font-weight: 800; color: #fbbf24; }
.bar-bg { height: 16rpx; background: #1e293b; border-radius: 999rpx; overflow: hidden; margin-bottom: 18rpx; }
.bar-fill { height: 100%; background: linear-gradient(90deg, #10b981, #fbbf24, #ef4444); }
.insight { color: #e2e8f0; font-size: 26rpx; line-height: 1.6; }
.adv-item { color: #cbd5e1; font-size: 26rpx; line-height: 1.6; margin-bottom: 12rpx; }
</style>

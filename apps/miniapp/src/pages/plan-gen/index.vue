<template>
  <view class="page-wrap">
    <view class="card">
      <view class="card-title">1. AI 智能训练计划生成器（Prompt Chaining）</view>
      <view class="sub-text" style="margin-bottom: 18rpx;">
        通过 4 步链式推理：安全禁忌筛查 → 分化容量蓝图 → 周计划表 → 鼓励语与缺席重排
      </view>

      <view class="form-row">
        <view class="field"><text class="label">身高(cm)</text><input v-model.number="form.height_cm" type="digit" class="inp" /></view>
        <view class="field"><text class="label">体重(kg)</text><input v-model.number="form.weight_kg" type="digit" class="inp" /></view>
        <view class="field"><text class="label">体脂(%)</text><input v-model.number="form.body_fat_pct" type="digit" class="inp" /></view>
      </view>

      <view class="form-row">
        <view class="field"><text class="label">每周天数</text><input v-model.number="form.days_per_week" type="number" class="inp" /></view>
        <view class="field" style="flex: 2;"><text class="label">伤病史 / 关节备注</text><input v-model="form.injuries" class="inp" /></view>
      </view>

      <view class="label">目标</view>
      <view class="chip-row">
        <view v-for="g in goals" :key="g.v" :class="['chip', form.goal === g.v ? 'on' : '']" @click="form.goal = g.v">{{ g.l }}</view>
      </view>

      <view class="label">可用器械</view>
      <view class="chip-row">
        <view v-for="e in equips" :key="e.v" :class="['chip', form.equipment === e.v ? 'on' : '']" @click="form.equipment = e.v">{{ e.l }}</view>
      </view>

      <view class="btn-primary" style="margin-top: 20rpx;" @click="runChain">
        {{ loading ? '4 步链式推理中...' : '生成 AI 科学周计划' }}
      </view>
    </view>

    <!-- Chain Trace + Schedule Result -->
    <view v-if="result" class="card">
      <view class="card-title">🔗 Prompt Chaining 推理链路</view>
      <view v-for="st in result.chain_steps" :key="st.step" class="step-row">
        <text class="badge">Step {{ st.step }}</text>
        <view style="flex: 1;">
          <view class="step-name">{{ st.name }}</view>
          <view class="sub-text">{{ st.summary }}</view>
        </view>
      </view>
    </view>

    <view v-if="result" class="card">
      <view class="card-title">📅 {{ result.split_name }}</view>
      <view class="tbl-head">
        <text class="c-day">日</text>
        <text class="c-ex">动作 / 部位</text>
        <text class="c-set">组×次</text>
        <text class="c-rest">休息</text>
      </view>
      <view v-for="(r, idx) in result.schedule_rows" :key="idx" class="tbl-row">
        <text class="c-day">{{ r.day }}</text>
        <view class="c-ex">
          <view class="ex-name">{{ r.exercise }}</view>
          <view class="sub-text">{{ r.focus }}</view>
        </view>
        <text class="c-set">{{ r.sets }} × {{ r.reps }}</text>
        <text class="c-rest sub-text">{{ r.rest }}</text>
      </view>
    </view>

    <view v-if="result" class="card coach-note">
      <view class="card-title">💬 AI 教练鼓励语</view>
      <text class="note-text">{{ result.encouragement }}</text>
    </view>

    <!-- Absence Dynamic Rescheduler -->
    <view class="card">
      <view class="card-title">🔄 缺席动态重排模拟</view>
      <view class="sub-text" style="margin-bottom: 14rpx;">测试某天/多天没练时，AI 如何科学调整后续计划</view>
      <view class="chip-row">
        <view class="chip" @click="simulateMiss(1)">缺席 1 天</view>
        <view class="chip" @click="simulateMiss(3)">连续缺席 3 天</view>
        <view class="chip" @click="simulateMiss(6)">出差缺席 6 天</view>
      </view>
      <view v-if="reschedule" class="resched-box">
        <view class="resched-title">{{ reschedule.title }}</view>
        <view class="sub-text" style="margin: 8rpx 0;">{{ reschedule.summary }}</view>
        <view v-for="(a, i) in reschedule.adjustments" :key="i" class="adj-line">• {{ a }}</view>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { reactive, ref } from 'vue'
import { api } from '@/api/client'

const loading = ref(false)
const result = ref<any>(null)
const reschedule = ref<any>(null)

const form = reactive({
  height_cm: 176,
  weight_kg: 74,
  body_fat_pct: 20,
  level: 'beginner',
  goal: 'fat_loss',
  days_per_week: 4,
  equipment: 'dumbbell',
  injuries: '右膝轻微不适',
})

const goals = [
  { v: 'fat_loss', l: '减脂' },
  { v: 'hypertrophy', l: '增肌' },
  { v: 'sculpt', l: '塑形' },
]
const equips = [
  { v: 'bodyweight', l: '无器械' },
  { v: 'dumbbell', l: '哑铃' },
  { v: 'gym', l: '健身房' },
]

async function runChain() {
  loading.value = true
  try {
    result.value = await api.generatePlanChain(form)
  } finally {
    loading.value = false
  }
}

async function simulateMiss(days: number) {
  reschedule.value = await api.rescheduleMissed({ missed_days: days, remaining_days_this_week: 2 })
}

runChain()
</script>

<style scoped lang="scss">
.form-row { display: flex; gap: 12rpx; margin-bottom: 16rpx; }
.field { flex: 1; }
.label { display: block; font-size: 22rpx; color: #94a3b8; margin-bottom: 8rpx; }
.inp { background: #0f172a; border: 1px solid rgba(148,163,184,0.25); border-radius: 12rpx; padding: 12rpx 14rpx; color: #fff; font-size: 26rpx; }
.chip-row { display: flex; flex-wrap: wrap; gap: 12rpx; margin-bottom: 16rpx; }
.chip { padding: 10rpx 22rpx; border-radius: 999rpx; background: #1e293b; color: #cbd5e1; font-size: 24rpx; }
.chip.on { background: rgba(16,185,129,0.2); color: #34d399; border: 1px solid #10b981; }
.step-row { display: flex; gap: 14rpx; align-items: flex-start; margin-bottom: 14rpx; }
.step-name { font-weight: 700; color: #f8fafc; font-size: 26rpx; }
.tbl-head, .tbl-row { display: flex; align-items: center; gap: 8rpx; padding: 12rpx 0; border-bottom: 1px solid rgba(148,163,184,0.1); }
.tbl-head { font-size: 22rpx; color: #94a3b8; }
.c-day { width: 88rpx; font-weight: 700; color: #34d399; font-size: 24rpx; }
.c-ex { flex: 1; }
.ex-name { font-weight: 600; color: #f1f5f9; font-size: 25rpx; }
.c-set { width: 150rpx; font-size: 23rpx; text-align: center; }
.c-rest { width: 84rpx; font-size: 22rpx; text-align: right; }
.coach-note { border-color: rgba(56,189,248,0.35); }
.note-text { color: #e2e8f0; font-size: 27rpx; line-height: 1.7; }
.resched-box { background: #0f172a; border-radius: 16rpx; padding: 20rpx; margin-top: 12rpx; }
.resched-title { font-weight: 700; color: #fbbf24; font-size: 28rpx; }
.adj-line { font-size: 24rpx; color: #cbd5e1; margin-top: 6rpx; }
</style>

<template>
  <view class="page-wrap">
    <!-- Summary KPIs -->
    <view class="kpi-grid">
      <view class="card kpi-box">
        <text class="kpi-num">{{ overview?.session_count ?? 0 }}</text>
        <text class="sub-text">近7天训练(次)</text>
      </view>
      <view class="card kpi-box">
        <text class="kpi-num">{{ overview?.total_volume_kg ?? 0 }}</text>
        <text class="sub-text">总容量(kg)</text>
      </view>
      <view class="card kpi-box">
        <text class="kpi-num pr">{{ overview?.pr_count ?? 0 }}</text>
        <text class="sub-text">PR 突破</text>
      </view>
    </view>

    <!-- Weekly Effective Sets per Muscle (MEV / MAV / MRV) -->
    <view class="card">
      <view class="card-title">肌群周有效组数（科学容量区间）</view>
      <view class="sub-text" style="margin-bottom: 18rpx;">
        主肌群按 1 组、辅肌群按 0.5 组折算；参考黄金增肌区间 (MEV ~ MAV)
      </view>

      <view v-for="item in overview?.muscle_volume || []" :key="item.muscle" class="muscle-row">
        <view class="row-between">
          <text class="muscle-name">{{ muscleLabel(item.muscle) }}</text>
          <text class="sub-text">
            {{ item.effective_sets }} 组 / 建议 {{ item.mev }}-{{ item.mav }} 组
            <text :class="['status-dot', item.status]">({{ statusText(item.status) }})</text>
          </text>
        </view>
        <view class="bar-bg">
          <view
            :class="['bar-fill', item.status]"
            :style="{ width: Math.min((item.effective_sets / item.mrv) * 100, 100) + '%' }"
          />
        </view>
      </view>
    </view>

    <!-- Weight & 7-Day Moving Average -->
    <view class="card">
      <view class="card-title">体重趋势与 7 日移动平均线 (MA7)</view>
      <view class="weight-input-row">
        <input v-model.number="todayWeight" type="digit" placeholder="输入今日体重 (kg)" class="w-input" />
        <view class="log-pill" @click="logWeight">记录</view>
      </view>

      <view v-for="pt in (overview?.weight_trend || []).slice(-7).reverse()" :key="pt.date" class="w-row">
        <view>
          <view class="w-date">{{ pt.date }}</view>
          <view class="sub-text">MA7 均线: {{ Number(pt.ma7_kg).toFixed(2) }} kg</view>
        </view>
        <text class="w-val">{{ Number(pt.weight_kg).toFixed(1) }} kg</text>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { api } from '@/api/client'

const overview = ref<any>(null)
const todayWeight = ref<number | ''>('')

const muscleLabels: Record<string, string> = {
  chest: '胸部',
  back: '背部',
  shoulders: '肩部',
  quads: '股四头肌',
  hamstrings: '腘绳肌',
  glutes: '臀部',
  biceps: '肱二头肌',
  triceps: '肱三头肌',
  core: '核心',
  calves: '小腿',
}

function muscleLabel(code: string) {
  return muscleLabels[code] || code
}

function statusText(s: string) {
  if (s === 'low') return '偏少'
  if (s === 'optimal') return '黄金区间'
  if (s === 'high') return '高容量'
  return '注意减载'
}

async function loadData() {
  try {
    overview.value = await api.getAnalyticsOverview(7)
  } catch {
    // offline
  }
}

onShow(() => {
  loadData()
})

async function logWeight() {
  if (!todayWeight.value || Number(todayWeight.value) < 30) {
    uni.showToast({ title: '请输入有效体重', icon: 'none' })
    return
  }
  const today = new Date().toISOString().slice(0, 10)
  await api.addBodyMetric({ recorded_date: today, weight_kg: Number(todayWeight.value) })
  todayWeight.value = ''
  uni.showToast({ title: '已更新体重与均线', icon: 'success' })
  loadData()
}
</script>

<style scoped lang="scss">
.kpi-grid {
  display: flex;
  gap: 16rpx;
}
.kpi-box {
  flex: 1;
  text-align: center;
  display: flex;
  flex-direction: column;
  padding: 22rpx 12rpx;
}
.kpi-num {
  font-size: 46rpx;
  font-weight: 700;
  color: #1d1d1f;
  font-variant-numeric: tabular-nums;
}
.kpi-num.pr {
  color: #2454d6;
}
.muscle-row {
  margin-bottom: 18rpx;
}
.row-between {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8rpx;
}
.muscle-name {
  font-weight: 600;
  color: #1f2937;
}
.bar-bg {
  height: 14rpx;
  background: #f1f5f9;
  border-radius: 999rpx;
  overflow: hidden;
}
.bar-fill {
  height: 100%;
  border-radius: 999rpx;
}
.bar-fill.low { background: #cbd5e1; }
.bar-fill.optimal { background: #10b981; }
.bar-fill.high { background: #f59e0b; }
.bar-fill.overreaching { background: #ef4444; }
.status-dot.optimal { color: #10b981; }
.status-dot.high { color: #d97706; }
.status-dot.overreaching { color: #ef4444; }
.weight-input-row {
  display: flex;
  gap: 14rpx;
  align-items: center;
  margin-bottom: 20rpx;
}
.w-input {
  flex: 1;
  background: #f5f5f7;
  border-radius: 999rpx;
  padding: 14rpx 24rpx;
  color: #1d1d1f;
}
.log-pill {
  background: #2454d6;
  color: #ffffff;
  font-size: 24rpx;
  font-weight: 600;
  padding: 14rpx 30rpx;
  border-radius: 999rpx;
}
.w-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 18rpx 0;
  border-top: 1rpx solid rgba(0, 0, 0, 0.05);
}
.w-date {
  font-size: 26rpx;
  font-weight: 600;
  color: #1d1d1f;
}
.w-val {
  font-size: 30rpx;
  font-weight: 700;
  color: #2454d6;
  font-variant-numeric: tabular-nums;
}
</style>

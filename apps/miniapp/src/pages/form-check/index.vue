<template>
  <view class="page-wrap">
    <view class="card">
      <view class="card-title">5. AI 视觉动作纠错（深蹲生物力学报告）</view>
      <view class="sub-text" style="margin-bottom: 14rpx;">
        选择检测到的视觉关键帧特征（或上传动作视频），生成结构化纠错与辅助练习
      </view>
      <view class="chip-row">
        <view
          v-for="tag in findingOptions"
          :key="tag"
          :class="['chip', selectedFindings.includes(tag) ? 'on' : '']"
          @click="toggleTag(tag)"
        >
          {{ tag }}
        </view>
      </view>
      <view class="btn-primary" @click="runCheck">生成 AI 动作纠错报告</view>
    </view>

    <view v-if="report" class="card">
      <view class="card-title">⚠️ 动作问题诊断（{{ report.exercise_name }}）</view>
      <view v-for="(err, idx) in report.errors" :key="idx" class="err-box">
        <view class="err-title">⚠️ 错误点 {{ idx + 1 }}：{{ err.title }}</view>
        <view class="err-line"><text class="k">描述：</text>{{ err.description }}</view>
        <view class="err-line"><text class="k warn">危害：</text>{{ err.hazard }}</view>
        <view class="err-line"><text class="k ok">纠正：</text>{{ err.correction }}</view>
      </view>
    </view>

    <view v-if="report" class="card">
      <view class="card-title">💡 推荐辅助纠正练习</view>
      <view v-for="(d, idx) in report.recommended_drills" :key="idx" class="drill-box">
        <view class="drill-name">{{ idx + 1 }}. {{ d.name }}</view>
        <view class="badge" style="margin: 8rpx 0;">{{ d.prescription }}</view>
        <view class="sub-text">{{ d.purpose }}</view>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { api } from '@/api/client'

const findingOptions = ['膝盖内扣', '背部略微弯曲', '下蹲深度不够']
const selectedFindings = ref<string[]>(['膝盖内扣', '背部略微弯曲', '下蹲深度不够'])
const report = ref<any>(null)

function toggleTag(tag: string) {
  if (selectedFindings.value.includes(tag)) {
    selectedFindings.value = selectedFindings.value.filter((t) => t !== tag)
  } else {
    selectedFindings.value.push(tag)
  }
}

async function runCheck() {
  report.value = await api.analyzeFormCheck({
    exercise_name: '深蹲',
    pose_findings: selectedFindings.value,
  })
}
runCheck()
</script>

<style scoped lang="scss">
.chip-row { display: flex; flex-wrap: wrap; gap: 12rpx; margin-bottom: 18rpx; }
.chip { padding: 10rpx 22rpx; border-radius: 999rpx; background: #1e293b; color: #cbd5e1; font-size: 24rpx; }
.chip.on { background: rgba(245,158,11,0.2); color: #fbbf24; border: 1px solid #f59e0b; }
.err-box { background: #0f172a; border-left: 6rpx solid #f59e0b; border-radius: 14rpx; padding: 18rpx; margin-bottom: 16rpx; }
.err-title { font-weight: 700; color: #fbbf24; margin-bottom: 8rpx; font-size: 27rpx; }
.err-line { font-size: 25rpx; color: #cbd5e1; line-height: 1.6; margin-bottom: 4rpx; }
.k { font-weight: 700; color: #94a3b8; }
.k.warn { color: #f87171; }
.k.ok { color: #34d399; }
.drill-box { background: #0f172a; border-radius: 14rpx; padding: 18rpx; margin-bottom: 14rpx; }
.drill-name { font-weight: 700; color: #f8fafc; font-size: 27rpx; }
</style>

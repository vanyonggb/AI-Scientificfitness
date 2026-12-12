<template>
  <view class="page-wrap">
    <view v-if="exercise">
      <!-- Top Title Header -->
      <view class="ex-header">
        <view class="page-heading" style="font-size: 44rpx;">{{ exercise.name }}</view>
        <view class="micro-label" style="margin-top: 6rpx;">
          {{ exercise.name_en }} · 来源：GitHub 开源动作图库 (free-exercise-db)
        </view>
      </view>

      <!-- Dual-Frame Animated Demonstration Card -->
      <view class="card demo-card">
        <view class="demo-stage" @click="previewImages">
          <image
            v-if="currentDemoImage"
            :src="currentDemoImage"
            mode="aspectFit"
            class="demo-main-img"
          />
          <view class="phase-pill">
            {{ activeFrame === 0 ? '阶段 1 · 起始姿态' : '阶段 2 · 顶峰发力' }}
          </view>
          <view class="loop-pill" @click.stop="toggleLoop">
            {{ isLooping ? '⏸ 暂停循环' : '▶ 自动演示' }}
          </view>
        </view>

        <!-- Side-by-Side Keyframe Selector -->
        <view v-if="exercise.images && exercise.images.length >= 2" class="frame-strip">
          <view
            :class="['frame-thumb-wrap', activeFrame === 0 ? 'frame-on' : '']"
            @click="selectFrame(0)"
          >
            <image :src="exercise.images[0]" mode="aspectFill" class="frame-thumb" />
            <text class="frame-cap">起始姿态</text>
          </view>
          <view
            :class="['frame-thumb-wrap', activeFrame === 1 ? 'frame-on' : '']"
            @click="selectFrame(1)"
          >
            <image :src="exercise.images[1]" mode="aspectFill" class="frame-thumb" />
            <text class="frame-cap">顶峰收缩</text>
          </view>
        </view>
      </view>

      <!-- Apple Bento 2x2 Scientific Specs Grid -->
      <view class="bento-grid" style="margin-bottom: 24rpx;">
        <view class="bento-card spec-box">
          <view class="micro-label">目标主肌群 (1.0组)</view>
          <view class="spec-val primary">{{ muscleLabel(exercise.primary_muscle) }}</view>
        </view>
        <view class="bento-card spec-box">
          <view class="micro-label">协同辅肌群 (0.5组)</view>
          <view class="spec-val">
            {{ secondaryMusclesText }}
          </view>
        </view>
        <view class="bento-card spec-box">
          <view class="micro-label">推荐动作节奏 (Tempo)</view>
          <view class="spec-val">{{ exercise.tempo || '3-1-1-0' }}</view>
          <view class="micro-label" style="font-size: 20rpx;">离心-停顿-向心-顶峰</view>
        </view>
        <view class="bento-card spec-box">
          <view class="micro-label">个人历史最佳 1RM</view>
          <view class="spec-val primary">
            {{ best1rm > 0 ? `${best1rm} kg` : '暂无记录' }}
          </view>
        </view>
      </view>

      <!-- Step-by-Step Biomechanics Breakdown -->
      <view class="card">
        <view class="card-title">动作执行拆解（Step-by-Step）</view>
        <view v-for="(cue, idx) in exercise.cues || []" :key="idx" class="step-item">
          <view class="step-num">{{ String(idx + 1).padStart(2, '0') }}</view>
          <view class="step-text">{{ cue }}</view>
        </view>
      </view>

      <!-- Breathing & Bracing Card -->
      <view class="card">
        <view class="card-title">呼吸与核心发力节奏</view>
        <view class="breath-text">{{ exercise.breathing }}</view>
      </view>

      <!-- Common Mistakes & Joint Safety Card -->
      <view v-if="(exercise.common_mistakes && exercise.common_mistakes.length) || (exercise.contraindications && exercise.contraindications.length)" class="card">
        <view class="card-title">常见错误与关节避坑</view>
        <view v-for="(err, idx) in exercise.common_mistakes || []" :key="idx" class="mistake-row">
          <text class="warn-dot">!</text>
          <text class="mistake-text">{{ err }}</text>
        </view>
        <view v-if="exercise.contraindications && exercise.contraindications.length" class="contra-box">
          <view class="micro-label">
            注意部位：{{ exercise.contraindications.map(injuryLabel).join('、') }} 不适者建议先降重或换替代动作
          </view>
          <view class="alt-link" @click="askCoachAlternative">
            问 AI 教练找无痛替代动作 →
          </view>
        </view>
      </view>
    </view>

    <view v-else class="card" style="text-align: center; padding: 60rpx 20rpx;">
      <text class="micro-label">正在加载动作拆解与示范图...</text>
    </view>
  </view>
</template>

<script setup lang="ts">
import { computed, onUnmounted, ref } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { api } from '@/api/client'

const exercise = ref<any>(null)
const best1rm = ref<number>(0)
const activeFrame = ref(0)
const isLooping = ref(true)
let loopTimer: ReturnType<typeof setInterval> | null = null

const muscleMap: Record<string, string> = {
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

const injuryMap: Record<string, string> = {
  shoulder: '肩关节',
  knee: '膝关节',
  lower_back: '下背部/腰椎',
}

function muscleLabel(code: string) {
  return muscleMap[code] || code
}

function injuryLabel(code: string) {
  return injuryMap[code] || code
}

const secondaryMusclesText = computed(() => {
  const list = exercise.value?.secondary_muscles || []
  return list.length ? list.map(muscleLabel).join(' · ') : '孤立单关节'
})

const currentDemoImage = computed(() => {
  const imgs = exercise.value?.images || []
  return imgs[activeFrame.value] || imgs[0] || ''
})

function startLoop() {
  stopLoop()
  loopTimer = setInterval(() => {
    const len = exercise.value?.images?.length || 0
    if (len >= 2 && isLooping.value) {
      activeFrame.value = (activeFrame.value + 1) % len
    }
  }, 1200)
}

function stopLoop() {
  if (loopTimer) {
    clearInterval(loopTimer)
    loopTimer = null
  }
}

function toggleLoop() {
  isLooping.value = !isLooping.value
}

function selectFrame(idx: number) {
  isLooping.value = false
  activeFrame.value = idx
}

function previewImages() {
  const imgs = exercise.value?.images || []
  if (imgs.length) {
    uni.previewImage({
      urls: imgs,
      current: imgs[activeFrame.value] || imgs[0],
    })
  }
}

function askCoachAlternative() {
  uni.switchTab({ url: '/pages/coach/index' })
}

onLoad(async (opts: any) => {
  const id = Number(opts?.id || 0)
  if (!id) return
  try {
    const [detail, perf] = await Promise.all([
      api.getExerciseDetail(id),
      api.getLastPerformance(id).catch(() => ({ best_1rm: 0 })),
    ])
    exercise.value = detail
    best1rm.value = perf?.best_1rm || 0
    if (detail?.images?.length >= 2) {
      startLoop()
    }
  } catch {
    uni.showToast({ title: '加载动作详情失败', icon: 'none' })
  }
})

onUnmounted(() => {
  stopLoop()
})
</script>

<style scoped lang="scss">
.ex-header {
  margin-bottom: 24rpx;
  padding: 4rpx 4rpx 0;
}
.demo-card {
  padding: 20rpx;
}
.demo-stage {
  position: relative;
  width: 100%;
  height: 440rpx;
  background: #f5f5f7;
  border-radius: 30rpx;
  overflow: hidden;
  display: flex;
  align-items: center;
  justify-content: center;
}
.demo-main-img {
  width: 100%;
  height: 100%;
}
.phase-pill {
  position: absolute;
  left: 18rpx;
  top: 18rpx;
  background: rgba(29, 29, 31, 0.78);
  color: #ffffff;
  font-size: 21rpx;
  font-weight: 600;
  padding: 6rpx 18rpx;
  border-radius: 999rpx;
}
.loop-pill {
  position: absolute;
  right: 18rpx;
  top: 18rpx;
  background: #2454d6;
  color: #ffffff;
  font-size: 21rpx;
  font-weight: 600;
  padding: 6rpx 18rpx;
  border-radius: 999rpx;
}
.frame-strip {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 16rpx;
  margin-top: 18rpx;
}
.frame-thumb-wrap {
  background: #f5f5f7;
  border-radius: 22rpx;
  padding: 10rpx;
  display: flex;
  align-items: center;
  gap: 14rpx;
  border: 2rpx solid transparent;
}
.frame-on {
  border-color: #2454d6;
  background: rgba(36, 84, 214, 0.05);
}
.frame-thumb {
  width: 96rpx;
  height: 76rpx;
  border-radius: 14rpx;
  background: #e8e8ed;
}
.frame-cap {
  font-size: 23rpx;
  font-weight: 600;
  color: #1d1d1f;
}
.spec-box {
  padding: 24rpx;
  display: flex;
  flex-direction: column;
  gap: 8rpx;
}
.spec-val {
  font-size: 30rpx;
  font-weight: 700;
  color: #1d1d1f;
}
.spec-val.primary {
  color: #2454d6;
}
.step-item {
  display: flex;
  gap: 16rpx;
  align-items: flex-start;
  padding: 16rpx 0;
  border-top: 1rpx solid rgba(0, 0, 0, 0.05);
}
.step-num {
  width: 44rpx;
  height: 44rpx;
  border-radius: 50%;
  background: rgba(36, 84, 214, 0.08);
  color: #2454d6;
  font-size: 22rpx;
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}
.step-text {
  flex: 1;
  font-size: 26rpx;
  color: #1d1d1f;
  line-height: 1.55;
}
.breath-text {
  font-size: 26rpx;
  color: #1d1d1f;
  line-height: 1.6;
}
.mistake-row {
  display: flex;
  gap: 14rpx;
  align-items: flex-start;
  margin-bottom: 12rpx;
}
.warn-dot {
  width: 34rpx;
  height: 34rpx;
  border-radius: 50%;
  background: #fee2e2;
  color: #dc2626;
  font-size: 22rpx;
  font-weight: 800;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  margin-top: 4rpx;
}
.mistake-text {
  font-size: 25rpx;
  color: #1d1d1f;
  line-height: 1.5;
}
.contra-box {
  margin-top: 16rpx;
  padding-top: 16rpx;
  border-top: 1rpx solid rgba(0, 0, 0, 0.05);
}
.alt-link {
  margin-top: 10rpx;
  color: #2454d6;
  font-size: 24rpx;
  font-weight: 600;
}
</style>

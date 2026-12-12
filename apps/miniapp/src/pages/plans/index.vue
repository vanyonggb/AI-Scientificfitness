<template>
  <view class="page-wrap">
    <!-- Top Tabs -->
    <view class="tab-bar">
      <view :class="['tab-item', activeTab === 'plans' ? 'active' : '']" @click="activeTab = 'plans'">
        科学训练计划
      </view>
      <view :class="['tab-item', activeTab === 'exercises' ? 'active' : '']" @click="switchToExercises">
        结构化动作库
      </view>
    </view>

    <!-- Plans View -->
    <view v-if="activeTab === 'plans'">
      <view class="filter-row">
        <view :class="['chip', sceneFilter === '' ? 'chip-active' : '']" @click="sceneFilter = ''">全部</view>
        <view :class="['chip', sceneFilter === 'gym' ? 'chip-active' : '']" @click="sceneFilter = 'gym'">健身房</view>
        <view :class="['chip', sceneFilter === 'home' ? 'chip-active' : '']" @click="sceneFilter = 'home'">居家</view>
      </view>

      <view v-for="plan in filteredPlans" :key="plan.id" class="card">
        <view class="row-between">
          <text class="badge">{{ plan.scene === 'home' ? '居家' : '健身房' }} · {{ plan.days_per_week }}练/周</text>
          <text v-if="plan.is_active" class="active-tag">当前启用</text>
          <text v-else class="link-btn" @click="activate(plan.id)">设为当前计划</text>
        </view>
        <view class="card-title" style="margin-top: 12rpx;">{{ plan.name }}</view>
        <view class="sub-text" style="margin-bottom: 18rpx;">{{ plan.description }}</view>

        <view v-for="day in plan.days" :key="day.id" class="day-bento-row" @click="startDay(day)">
          <view style="flex: 1; padding-right: 16rpx;">
            <view class="day-bento-title">{{ day.title }}</view>
            <view class="sub-text">{{ day.exercises.map((e: any) => e.exercise?.name).join(' · ') }}</view>
          </view>
          <view class="start-pill">开练</view>
        </view>
      </view>
    </view>

    <!-- Exercises Library View -->
    <view v-if="activeTab === 'exercises'">
      <view class="filter-row">
        <view
          v-for="muscleItem in muscleOptions"
          :key="muscleItem.code"
          :class="['chip', muscleFilter === muscleItem.code ? 'chip-active' : '']"
          @click="selectMuscle(muscleItem.code)"
        >
          {{ muscleItem.label }}
        </view>
      </view>

      <view
        v-for="ex in exercises"
        :key="ex.id"
        class="card ex-card-row"
        @click="openExerciseDetail(ex.id)"
      >
        <image
          v-if="ex.images && ex.images.length"
          :src="ex.images[0]"
          mode="aspectFill"
          class="ex-thumb"
        />
        <view v-else class="ex-thumb-placeholder">◈</view>
        <view class="ex-info">
          <view class="row-between">
            <text class="card-title" style="margin-bottom: 4rpx;">{{ ex.name }}</text>
            <text class="badge-soft">{{ equipLabel(ex.equipment) }}</text>
          </view>
          <view class="sub-text" style="margin-bottom: 8rpx;">
            主肌群：{{ muscleLabel(ex.primary_muscle) }} · 节奏 {{ ex.tempo || '3-1-1-0' }}
          </view>
          <view class="ex-cue-preview">
            {{ ex.cues?.[0] || '点击查看双帧示范与完整动作拆解' }}
          </view>
          <view class="ex-enter-link">查看动作拆解与双帧示范 ›</view>
        </view>
      </view>

      <view v-if="exercises.length === 0" class="card" style="text-align: center;">
        <text class="sub-text">正在加载动作库...</text>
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
const activeTab = ref<'plans' | 'exercises'>('plans')
const sceneFilter = ref('')
const muscleFilter = ref('')
const exercises = ref<any[]>([])

const muscleOptions = [
  { code: '', label: '全部' },
  { code: 'chest', label: '胸' },
  { code: 'back', label: '背' },
  { code: 'shoulders', label: '肩' },
  { code: 'quads', label: '股四头' },
  { code: 'hamstrings', label: '腘绳肌' },
  { code: 'glutes', label: '臀' },
  { code: 'core', label: '核心' },
]

const filteredPlans = computed(() =>
  sceneFilter.value ? store.plans.filter((p) => p.scene === sceneFilter.value) : store.plans
)

const muscleLabelMap: Record<string, string> = {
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

const equipLabelMap: Record<string, string> = {
  barbell: '杠铃',
  dumbbell: '哑铃',
  cable: '绳索/龙门架',
  machine: '固定器械',
  bodyweight: '徒手',
}

function muscleLabel(code: string) {
  return muscleLabelMap[code] || code
}

function equipLabel(code: string) {
  return equipLabelMap[code] || code
}

onShow(async () => {
  store.fetchBootstrap()
  if (exercises.value.length === 0) {
    try {
      exercises.value = await api.listExercises()
    } catch {
      // offline
    }
  }
})

async function activate(planId: number) {
  await api.activatePlan(planId)
  await store.fetchBootstrap()
  uni.showToast({ title: '已切换当前计划', icon: 'success' })
}

function startDay(day: any) {
  store.setActiveDayForWorkout(day)
  uni.navigateTo({ url: '/pages/workout/index' })
}

function openExerciseDetail(exerciseId: number) {
  uni.navigateTo({ url: `/pages/exercise-detail/index?id=${exerciseId}` })
}

async function switchToExercises() {
  activeTab.value = 'exercises'
  if (exercises.value.length === 0) {
    exercises.value = await api.listExercises()
  }
}

async function selectMuscle(code: string) {
  muscleFilter.value = code
  exercises.value = await api.listExercises({ muscle: code || undefined })
}
</script>

<style scoped lang="scss">
.tab-bar {
  display: flex;
  background: #e8e8ed;
  border-radius: 999rpx;
  padding: 6rpx;
  margin-bottom: 24rpx;
}
.tab-item {
  flex: 1;
  text-align: center;
  padding: 14rpx 0;
  border-radius: 999rpx;
  color: #86868b;
  font-weight: 600;
}
.tab-item.active {
  background: #ffffff;
  color: #1d1d1f;
  box-shadow: 0 4rpx 12rpx rgba(0, 0, 0, 0.06);
}
.filter-row {
  display: flex;
  flex-wrap: wrap;
  gap: 12rpx;
  margin-bottom: 20rpx;
}
.chip {
  padding: 10rpx 24rpx;
  border-radius: 999rpx;
  background: #ffffff;
  color: #86868b;
  font-size: 24rpx;
  border: 1rpx solid rgba(0, 0, 0, 0.05);
}
.chip-active {
  background: #2454d6;
  color: #ffffff;
  border: 1rpx solid #2454d6;
  font-weight: 600;
}
.row-between {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.active-tag {
  color: #2454d6;
  font-size: 23rpx;
  font-weight: 700;
}
.link-btn {
  color: #2454d6;
  font-size: 23rpx;
  font-weight: 600;
}
.cue-item {
  font-size: 25rpx;
  color: #1d1d1f;
  margin-top: 6rpx;
}
.day-bento-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20rpx 0;
  border-top: 1rpx solid rgba(0, 0, 0, 0.05);
}
.day-bento-title {
  font-size: 27rpx;
  font-weight: 700;
  color: #1d1d1f;
  margin-bottom: 4rpx;
}
.start-pill {
  background: #2454d6;
  color: #ffffff;
  font-size: 23rpx;
  font-weight: 600;
  padding: 10rpx 26rpx;
  border-radius: 999rpx;
  flex-shrink: 0;
}
.ex-card-row {
  display: flex;
  gap: 20rpx;
  align-items: center;
  padding: 24rpx;
}
.ex-thumb {
  width: 148rpx;
  height: 148rpx;
  border-radius: 26rpx;
  background: #f5f5f7;
  flex-shrink: 0;
}
.ex-thumb-placeholder {
  width: 148rpx;
  height: 148rpx;
  border-radius: 26rpx;
  background: #f5f5f7;
  color: #86868b;
  font-size: 44rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}
.ex-info {
  flex: 1;
  min-width: 0;
}
.ex-cue-preview {
  font-size: 23rpx;
  color: #1d1d1f;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.ex-enter-link {
  font-size: 22rpx;
  color: #2454d6;
  font-weight: 600;
  margin-top: 8rpx;
}
</style>

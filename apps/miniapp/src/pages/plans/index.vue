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

        <van-cell-group :border="false">
          <van-cell
            v-for="day in plan.days"
            :key="day.id"
            :title="day.title"
            :label="day.exercises.map((e: any) => e.exercise?.name).join(' · ')"
            center
          >
            <template #right-icon>
              <van-button type="primary" size="small" round @click="startDay(day)">开练</van-button>
            </template>
          </van-cell>
        </van-cell-group>
      </view>
    </view>

    <!-- Exercises Library View -->
    <view v-else>
      <view class="filter-row">
        <view
          v-for="m in muscleOptions"
          :key="m.code"
          :class="['chip', muscleFilter === m.code ? 'chip-active' : '']"
          @click="selectMuscle(m.code)"
        >
          {{ m.label }}
        </view>
      </view>

      <view v-for="ex in exercises" :key="ex.id" class="card">
        <view class="row-between">
          <text class="card-title" style="margin-bottom: 4rpx;">{{ ex.name }}</text>
          <text class="badge">{{ ex.equipment }}</text>
        </view>
        <view class="sub-text" style="margin-bottom: 12rpx;">
          主肌群：{{ ex.primary_muscle }} · 呼吸：{{ ex.breathing }}
        </view>
        <view v-for="(cue, i) in ex.cues" :key="i" class="cue-item">
          • {{ cue }}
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

onShow(() => {
  store.fetchBootstrap()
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
  background: #ffffff;
  border-radius: 999rpx;
  padding: 8rpx;
  margin-bottom: 24rpx;
  box-shadow: 0 4rpx 16rpx rgba(15, 23, 42, 0.04);
}
.tab-item {
  flex: 1;
  text-align: center;
  padding: 16rpx 0;
  border-radius: 999rpx;
  color: #6b7280;
  font-weight: 600;
}
.tab-item.active {
  background: #6c5ce7;
  color: #ffffff;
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
  color: #4b5563;
  font-size: 24rpx;
  border: 1px solid #e5e7eb;
}
.chip-active {
  background: #f3f0ff;
  color: #6c5ce7;
  border: 1px solid #6c5ce7;
  font-weight: 600;
}
.row-between {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.active-tag {
  color: #10b981;
  font-size: 24rpx;
  font-weight: 700;
}
.link-btn {
  color: #6c5ce7;
  font-size: 24rpx;
  font-weight: 600;
}
.cue-item {
  font-size: 25rpx;
  color: #374151;
  margin-top: 6rpx;
}
</style>

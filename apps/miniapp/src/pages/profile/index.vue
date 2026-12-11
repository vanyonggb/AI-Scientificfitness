<template>
  <view class="page-wrap">
    <view class="card">
      <view class="card-title">个人科学评估档案</view>
      <view class="sub-text" style="margin-bottom: 20rpx;">
        更新后自动重算 BMR、TDEE、三大营养素及推荐分化，并同步至 AI 科学教练上下文。
      </view>

      <view class="form-item">
        <text class="label">昵称</text>
        <input v-model="form.nickname" class="f-input" />
      </view>
      <view class="form-row">
        <view class="form-item half">
          <text class="label">年龄</text>
          <input v-model.number="form.age" type="number" class="f-input" />
        </view>
        <view class="form-item half">
          <text class="label">身高 (cm)</text>
          <input v-model.number="form.height_cm" type="digit" class="f-input" />
        </view>
      </view>
      <view class="form-row">
        <view class="form-item half">
          <text class="label">体重 (kg)</text>
          <input v-model.number="form.weight_kg" type="digit" class="f-input" />
        </view>
        <view class="form-item half">
          <text class="label">每周训练天数</text>
          <input v-model.number="form.days_per_week" type="number" class="f-input" />
        </view>
      </view>

      <view class="form-item">
        <text class="label">核心目标</text>
        <view class="opt-row">
          <view
            v-for="g in goalOptions"
            :key="g.val"
            :class="['opt-pill', form.goal === g.val ? 'active' : '']"
            @click="form.goal = g.val"
          >
            {{ g.label }}
          </view>
        </view>
      </view>

      <view class="form-item">
        <text class="label">训练场景与器械</text>
        <view class="opt-row">
          <view
            v-for="e in equipOptions"
            :key="e.val"
            :class="['opt-pill', form.equipment === e.val ? 'active' : '']"
            @click="form.equipment = e.val"
          >
            {{ e.label }}
          </view>
        </view>
      </view>

      <view class="form-item">
        <text class="label">伤病或关节不适备注（供 AI 教练避坑）</text>
        <input v-model="form.injuries" placeholder="例如：右肩前侧不适 / 无" class="f-input" />
      </view>

      <view style="margin-top: 24rpx;">
        <van-button type="primary" block round @click="saveProfile">
          保存并重新测算科学方案
        </van-button>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { reactive } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { api } from '@/api/client'
import { useFitnessStore } from '@/stores/fitness'

const store = useFitnessStore()
const form = reactive({
  nickname: '科学训练者',
  gender: 'male',
  age: 26,
  height_cm: 176,
  weight_kg: 72.5,
  days_per_week: 4,
  goal: 'hypertrophy',
  equipment: 'commercial_gym',
  injuries: '',
})

const goalOptions = [
  { val: 'hypertrophy', label: '科学增肌' },
  { val: 'fat_loss', label: '减脂塑形' },
  { val: 'strength', label: '力量提升' },
  { val: 'maintain', label: '体成分重组' },
]

const equipOptions = [
  { val: 'commercial_gym', label: '商业健身房' },
  { val: 'home_dumbbell', label: '居家哑铃' },
  { val: 'bodyweight', label: '纯徒手' },
]

onShow(async () => {
  const p = store.profile || (await api.getProfile())
  Object.assign(form, {
    nickname: p.nickname,
    gender: p.gender,
    age: p.age,
    height_cm: p.height_cm,
    weight_kg: p.weight_kg,
    days_per_week: p.days_per_week,
    goal: p.goal,
    equipment: p.equipment,
    injuries: p.injuries || '',
  })
})

async function saveProfile() {
  await api.updateProfile(form)
  await store.fetchBootstrap()
  uni.showToast({ title: '科学档案已更新', icon: 'success' })
  setTimeout(() => uni.navigateBack(), 600)
}
</script>

<style scoped lang="scss">
.form-row {
  display: flex;
  gap: 16rpx;
}
.half {
  flex: 1;
}
.form-item {
  margin-bottom: 20rpx;
}
.label {
  display: block;
  font-size: 24rpx;
  color: #6b7280;
  margin-bottom: 10rpx;
}
.f-input {
  background: #f3f4f6;
  border-radius: 16rpx;
  padding: 16rpx 20rpx;
  color: #1f2937;
}
.opt-row {
  display: flex;
  flex-wrap: wrap;
  gap: 12rpx;
}
.opt-pill {
  padding: 12rpx 22rpx;
  border-radius: 999rpx;
  background: #f3f4f6;
  color: #4b5563;
  font-size: 24rpx;
}
.opt-pill.active {
  background: #f3f0ff;
  color: #6c5ce7;
  border: 1px solid #6c5ce7;
  font-weight: 600;
}
</style>

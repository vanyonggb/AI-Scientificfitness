<template>
  <view class="page-wrap">
    <view class="card">
      <view class="card-title">4. AI 饮食拍照分析（多模态营养师）</view>
      <view class="upload-box" @click="choosePhoto">
        <image v-if="previewImg" :src="previewImg" mode="aspectFill" class="preview-img" />
        <view v-else class="upload-placeholder">
          <text style="font-size: 48rpx;">📷</text>
          <text class="sub-text">点击拍照或从相册上传午餐照片</text>
        </view>
      </view>
      <text class="label">餐食补充描述（支持直接文字或照片+描述）</text>
      <input v-model="mealDesc" class="inp" style="margin-bottom: 16rpx;" />
      <view class="btn-primary" @click="analyze">{{ loading ? 'AI 营养师识别中...' : '识别热量与营养素' }}</view>
    </view>

    <view v-if="res" class="card">
      <view class="row-between">
        <text class="card-title">估算总热量</text>
        <text class="badge">减脂友好度 {{ res.goal_score }}/10</text>
      </view>
      <view class="kcal-val">{{ res.total_kcal_range }}</view>

      <view class="macro-row">
        <view class="m-box"><text class="m-num c">{{ res.macros.carbs_g }}g ({{ res.macros.carbs_pct }}%)</text><text class="sub-text">碳水</text></view>
        <view class="m-box"><text class="m-num p">{{ res.macros.protein_g }}g ({{ res.macros.protein_pct }}%)</text><text class="sub-text">蛋白质</text></view>
        <view class="m-box"><text class="m-num f">{{ res.macros.fat_g }}g ({{ res.macros.fat_pct }}%)</text><text class="sub-text">脂肪</text></view>
      </view>

      <view v-for="(item, i) in res.items" :key="i" class="food-row">
        <view class="row-between">
          <text class="food-name">{{ item.name }}</text>
          <text class="food-kcal">{{ item.weight_range_g }} · {{ item.kcal_range }}</text>
        </view>
        <view class="sub-text">{{ item.oil_note }}</view>
      </view>
    </view>

    <view v-if="res" class="card">
      <view class="card-title">🥗 减脂期饮食调整建议</view>
      <view v-for="(tip, i) in res.adjustments" :key="i" class="tip-line">{{ i + 1 }}. {{ tip }}</view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { api } from '@/api/client'

const mealDesc = ref('一碗米饭、一份宫保鸡丁、一份清炒西兰花')
const previewImg = ref('')
const loading = ref(false)
const res = ref<any>(null)

function choosePhoto() {
  uni.chooseImage({
    count: 1,
    sizeType: ['compressed'],
    success: (r) => {
      previewImg.value = r.tempFilePaths[0]
    },
  })
}

async function analyze() {
  loading.value = true
  try {
    res.value = await api.analyzeFoodPhoto({
      meal_description: mealDesc.value,
      goal_override: 'fat_loss',
    })
  } finally {
    loading.value = false
  }
}
analyze()
</script>

<style scoped lang="scss">
.upload-box { height: 240rpx; border: 2rpx dashed rgba(16,185,129,0.45); border-radius: 18rpx; overflow: hidden; margin-bottom: 18rpx; display: flex; align-items: center; justify-content: center; background: #0f172a; }
.preview-img { width: 100%; height: 100%; }
.upload-placeholder { display: flex; flex-direction: column; align-items: center; gap: 8rpx; }
.label { display: block; font-size: 22rpx; color: #94a3b8; margin-bottom: 8rpx; }
.inp { background: #0f172a; border: 1px solid rgba(148,163,184,0.25); border-radius: 12rpx; padding: 14rpx; color: #fff; }
.row-between { display: flex; justify-content: space-between; align-items: center; }
.kcal-val { font-size: 46rpx; font-weight: 800; color: #10b981; margin: 12rpx 0 18rpx; }
.macro-row { display: flex; gap: 12rpx; margin-bottom: 18rpx; }
.m-box { flex: 1; background: #0f172a; border-radius: 14rpx; padding: 14rpx 8rpx; text-align: center; display: flex; flex-direction: column; }
.m-num { font-weight: 700; font-size: 25rpx; }
.m-num.c { color: #fbbf24; }
.m-num.p { color: #38bdf8; }
.m-num.f { color: #f472b6; }
.food-row { padding: 14rpx 0; border-top: 1px solid rgba(148,163,184,0.12); }
.food-name { font-weight: 700; color: #f1f5f9; }
.food-kcal { color: #34d399; font-size: 24rpx; }
.tip-line { color: #cbd5e1; font-size: 26rpx; line-height: 1.6; margin-bottom: 10rpx; }
</style>

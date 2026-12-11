<template>
  <view class="home-page">
    <!-- Top Search Bar (Keep-style translucent white pill) -->
    <view class="search-bar" @click="goTab('/pages/coach/index')">
      <text class="search-icon">🔍</text>
      <text class="search-placeholder">搜索科学动作、减脂计划、问 AI 教练...</text>
    </view>

    <!-- 4 Pastel Feature Tiles -->
    <view class="tile-grid">
      <view
        v-for="tile in quickTiles"
        :key="tile.url"
        class="pastel-tile"
        :style="{ background: tile.bg }"
        @click="goPage(tile.url)"
      >
        <text class="tile-title">{{ tile.title }}</text>
        <text class="tile-emoji">{{ tile.icon }}</text>
      </view>
    </view>

    <!-- White Rounded Content Sheet -->
    <view class="content-sheet">
      <!-- Segmented Pill Switch -->
      <view class="seg-wrap">
        <view
          :class="['seg-item', mainTab === 'challenge' ? 'seg-active' : '']"
          @click="mainTab = 'challenge'"
        >
          🏆 科学计划 & 挑战赛
        </view>
        <view
          :class="['seg-item', mainTab === 'gear' ? 'seg-active' : '']"
          @click="mainTab = 'gear'"
        >
          🛍️ 运动装备
        </view>
      </view>

      <!-- Sub Tabs -->
      <view v-if="mainTab === 'challenge'" class="sub-tab-row">
        <view
          :class="['sub-tab', subTab === 'active' ? 'sub-tab-on' : '']"
          @click="subTab = 'active'"
        >
          <text>正在进行</text>
          <view v-if="subTab === 'active'" class="sub-underline" />
        </view>
        <view
          :class="['sub-tab', subTab === 'ai' ? 'sub-tab-on' : '']"
          @click="subTab = 'ai'"
        >
          <text>AI 科学实验室</text>
          <view v-if="subTab === 'ai'" class="sub-underline" />
        </view>
      </view>

      <!-- 2-Column Waterfall Poster Cards (Active Plans & Challenges) -->
      <view v-if="mainTab === 'challenge' && subTab === 'active'" class="waterfall-grid">
        <!-- Card 1: Today's Active Plan Hero Poster -->
        <view class="poster-card" @click="startTodayWorkout">
          <view class="poster-cover cover-purple">
            <view class="poster-brand">SciFit 科学分化</view>
            <view class="poster-main-title">{{ nextDay?.title || '上肢力量 A' }}</view>
            <view class="poster-sub">渐进超负荷 · 1RM 自动追踪</view>
            <view class="poster-bottom-row">
              <text class="poster-pill">立即开练</text>
              <text class="poster-count">🔥 {{ activePlan?.days_per_week || 4 }}练/周</text>
            </view>
          </view>
          <view class="poster-info">
            <view class="hash-tag">#渐进超负荷</view>
            <view class="hash-tag">#组间自动计时</view>
            <view class="poster-desc">{{ activePlan?.name || '经典上下肢 4 日科学增肌' }}</view>
          </view>
        </view>

        <!-- Card 2: Online Running Challenge Poster -->
        <view class="poster-card" @click="goPage('/pages/community/index')">
          <view class="poster-cover cover-amber">
            <view class="poster-brand">SciFit 奖牌赛</view>
            <view class="poster-main-title">21天配速进化论</view>
            <view class="poster-sub">累计 30KM 解锁破风勋章</view>
            <view class="poster-bottom-row">
              <text class="poster-pill">跑步或开合跳</text>
              <text class="poster-count">👤 12480</text>
            </view>
          </view>
          <view class="poster-info">
            <view class="hash-tag">#每日2公里完赛</view>
            <view class="hash-tag">#一键生成打卡文案</view>
            <view class="poster-desc">线上跑步打卡挑战赛 · 特别篇</view>
          </view>
        </view>

        <!-- Card 3: Today's Scientific Nutrition & TDEE Poster -->
        <view class="poster-card" @click="goPage('/pages/food-vision/index')">
          <view class="poster-cover cover-mint">
            <view class="poster-brand">AI 营养师</view>
            <view class="poster-main-title">{{ profile?.nutrition?.target_calories || 2185 }} kcal</view>
            <view class="poster-sub">
              蛋白 {{ profile?.nutrition?.protein_g || 152 }}g · 碳水 {{ profile?.nutrition?.carbs_g || 257 }}g
            </view>
            <view class="poster-bottom-row">
              <text class="poster-pill">拍照算热量</text>
              <text class="poster-count">🥗 减脂控卡</text>
            </view>
          </view>
          <view class="poster-info">
            <view class="hash-tag">#TDEE {{ profile?.nutrition?.tdee || 2635 }}</view>
            <view class="poster-desc">午餐随手一拍，秒出热量与三大营养素</view>
          </view>
        </view>

        <!-- Card 4: Weekly Health Report Poster -->
        <view class="poster-card" @click="goPage('/pages/health-report/index')">
          <view class="poster-cover cover-blue">
            <view class="poster-brand">多源健康周报</view>
            <view class="poster-main-title">疲劳指数评估</view>
            <view class="poster-sub">心率 · 睡眠 · 步数交叉分析</view>
            <view class="poster-bottom-row">
              <text class="poster-pill">查看周报</text>
              <text class="poster-count">⚡ 智能减载</text>
            </view>
          </view>
          <view class="poster-info">
            <view class="hash-tag">#72小时恢复建议</view>
            <view class="poster-desc">手表数据同步，科学掌控下周训练强度</view>
          </view>
        </view>
      </view>

      <!-- Sub Tab 2: Full 8-Module AI Lab (Vant Cell List) -->
      <view v-if="mainTab === 'challenge' && subTab === 'ai'" style="margin-top: 12rpx;">
        <van-cell-group :border="false">
          <van-cell
            v-for="item in aiLabEntries"
            :key="item.url"
            :title="`${item.icon} ${item.title}`"
            :label="item.desc"
            is-link
            @click="goPage(item.url)"
          />
        </van-cell-group>
      </view>

      <!-- Tab 2: Sports Gear Mall Preview -->
      <view v-if="mainTab === 'gear'" class="waterfall-grid" style="margin-top: 16rpx;">
        <view class="poster-card" @click="goPage('/pages/commerce/index')">
          <view class="poster-cover cover-pink">
            <view class="poster-brand">护膝精选</view>
            <view class="poster-main-title">10mm 防滑垫</view>
            <view class="poster-sub">居家 HIIT 跳跃缓震首选</view>
            <view class="poster-bottom-row">
              <text class="poster-pill">¥129</text>
              <text class="poster-count">⭐ AI 推荐</text>
            </view>
          </view>
          <view class="poster-info">
            <view class="hash-tag">#缓冲膝盖冲击</view>
            <view class="poster-desc">加厚高回弹防滑瑜伽垫（10mm）</view>
          </view>
        </view>

        <view class="poster-card" @click="goPage('/pages/commerce/index')">
          <view class="poster-cover cover-indigo">
            <view class="poster-brand">关节保护</view>
            <view class="poster-main-title">专业髌骨带</view>
            <view class="poster-sub">稳固髌腱 · 减缓深蹲酸胀</view>
            <view class="poster-bottom-row">
              <text class="poster-pill">¥69</text>
              <text class="poster-count">⭐ AI 推荐</text>
            </view>
          </view>
          <view class="poster-info">
            <view class="hash-tag">#HIIT与跑步必备</view>
            <view class="poster-desc">进入 AI 智能装备导购 & 会员中心</view>
          </view>
        </view>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { useFitnessStore } from '@/stores/fitness'

const store = useFitnessStore()
const profile = computed(() => store.profile)
const activePlan = computed(() => store.activePlan)
const nextDay = computed(() => activePlan.value?.days?.[0] || null)

const mainTab = ref<'challenge' | 'gear'>('challenge')
const subTab = ref<'active' | 'ai'>('active')

const quickTiles = [
  { title: 'AI 计划链', icon: '📋', bg: 'linear-gradient(145deg, #FFF7ED, #FFEDD5)', url: '/pages/plan-gen/index' },
  { title: '语音陪跑', icon: '🎧', bg: 'linear-gradient(145deg, #ECFEFF, #CFFAFE)', url: '/pages/running-coach/index' },
  { title: '拍照热量', icon: '🍱', bg: 'linear-gradient(145deg, #FDF2F8, #FCE7F3)', url: '/pages/food-vision/index' },
  { title: '动作纠错', icon: '🎥', bg: 'linear-gradient(145deg, #EFF6FF, #DBEAFE)', url: '/pages/form-check/index' },
]

const aiLabEntries = [
  { icon: '📋', title: '1. 智能训练计划生成器', desc: '4步 Prompt Chaining + 缺席动态重排', url: '/pages/plan-gen/index' },
  { icon: '📊', title: '2. 多源身体状态周报', desc: '手表心率/睡眠/步数 + 疲劳指数评估', url: '/pages/health-report/index' },
  { icon: '🎧', title: '3. AI 实时语音陪跑教练', desc: '配速/心率实时反馈 + TTS 语音播报', url: '/pages/running-coach/index' },
  { icon: '🍱', title: '4. AI 饮食拍照分析', desc: '识别热量区间 + 三大营养素 + 减脂微调', url: '/pages/food-vision/index' },
  { icon: '🎥', title: '5. AI 视觉动作纠错', desc: '深蹲生物力学报告 + 2个辅助纠正练习', url: '/pages/form-check/index' },
  { icon: '🏃', title: '6. 社区挑战赛与打卡文案', desc: '3大线上赛事 + 5种风格一键朋友圈文案', url: '/pages/community/index' },
  { icon: '🛒', title: '7-8. 智能装备导购 & AI会员', desc: '朋友式护膝推荐 + 3大场景转化弹窗', url: '/pages/commerce/index' },
]

onShow(() => {
  store.fetchBootstrap()
})

function startTodayWorkout() {
  if (!nextDay.value) {
    uni.switchTab({ url: '/pages/plans/index' })
    return
  }
  store.setActiveDayForWorkout(nextDay.value)
  uni.navigateTo({ url: '/pages/workout/index' })
}

function goPage(url: string) {
  uni.navigateTo({ url })
}

function goTab(url: string) {
  uni.switchTab({ url })
}
</script>

<style scoped lang="scss">
.home-page {
  min-height: 100vh;
  background: linear-gradient(180deg, #ede9fe 0%, #f5f3ff 180rpx, #f5f7fa 320rpx);
  padding-top: 16rpx;
}
.search-bar {
  margin: 0 28rpx 24rpx;
  height: 76rpx;
  background: rgba(255, 255, 255, 0.92);
  border-radius: 999rpx;
  padding: 0 28rpx;
  display: flex;
  align-items: center;
  gap: 12rpx;
  box-shadow: 0 4rpx 16rpx rgba(108, 92, 231, 0.06);
}
.search-icon {
  font-size: 28rpx;
}
.search-placeholder {
  font-size: 26rpx;
  color: #9ca3af;
}
.tile-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16rpx;
  padding: 0 28rpx 28rpx;
}
.pastel-tile {
  height: 146rpx;
  border-radius: 26rpx;
  padding: 18rpx 14rpx;
  box-sizing: border-box;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  border: 1px solid rgba(255, 255, 255, 0.85);
  box-shadow: 0 6rpx 18rpx rgba(15, 23, 42, 0.04);
}
.tile-title {
  font-size: 24rpx;
  font-weight: 700;
  color: #1f2937;
}
.tile-emoji {
  font-size: 46rpx;
  align-self: flex-end;
  line-height: 1;
}
.content-sheet {
  background: #ffffff;
  border-radius: 36rpx 36rpx 0 0;
  padding: 28rpx 24rpx 120rpx;
  min-height: 70vh;
  box-shadow: 0 -8rpx 28rpx rgba(15, 23, 42, 0.03);
}
.seg-wrap {
  display: flex;
  background: #f3f4f6;
  border-radius: 999rpx;
  padding: 6rpx;
  margin-bottom: 24rpx;
}
.seg-item {
  flex: 1;
  text-align: center;
  padding: 16rpx 0;
  border-radius: 999rpx;
  font-size: 27rpx;
  font-weight: 600;
  color: #6b7280;
}
.seg-active {
  background: #ffffff;
  color: #111827;
  box-shadow: 0 4rpx 12rpx rgba(15, 23, 42, 0.06);
}
.sub-tab-row {
  display: flex;
  justify-content: space-around;
  margin-bottom: 24rpx;
}
.sub-tab {
  display: flex;
  flex-direction: column;
  align-items: center;
  font-size: 28rpx;
  color: #9ca3af;
  font-weight: 600;
}
.sub-tab-on {
  color: #111827;
  font-weight: 700;
}
.sub-underline {
  width: 48rpx;
  height: 6rpx;
  border-radius: 999rpx;
  background: #6c5ce7;
  margin-top: 8rpx;
}
.waterfall-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20rpx;
}
.poster-card {
  background: #f9fafb;
  border-radius: 26rpx;
  overflow: hidden;
  box-shadow: 0 6rpx 20rpx rgba(15, 23, 42, 0.04);
}
.poster-cover {
  height: 290rpx;
  padding: 22rpx;
  box-sizing: border-box;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  color: #ffffff;
}
.cover-purple { background: linear-gradient(145deg, #7c5cff, #4c1d95); }
.cover-amber { background: linear-gradient(145deg, #b45309, #451a03); }
.cover-mint { background: linear-gradient(145deg, #10b981, #065f46); }
.cover-blue { background: linear-gradient(145deg, #3b82f6, #1e3a8a); }
.cover-pink { background: linear-gradient(145deg, #ec4899, #831843); }
.cover-indigo { background: linear-gradient(145deg, #6366f1, #312e81); }
.poster-brand {
  font-size: 20rpx;
  opacity: 0.85;
  font-weight: 600;
}
.poster-main-title {
  font-size: 36rpx;
  font-weight: 800;
  line-height: 1.25;
}
.poster-sub {
  font-size: 22rpx;
  opacity: 0.9;
}
.poster-bottom-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.poster-pill {
  background: rgba(0, 0, 0, 0.32);
  padding: 4rpx 14rpx;
  border-radius: 999rpx;
  font-size: 20rpx;
}
.poster-count {
  font-size: 20rpx;
  background: rgba(255, 255, 255, 0.9);
  color: #1f2937;
  padding: 4rpx 12rpx;
  border-radius: 999rpx;
  font-weight: 700;
}
.poster-info {
  padding: 18rpx;
}
.hash-tag {
  font-size: 22rpx;
  color: #6c5ce7;
  font-weight: 600;
  line-height: 1.45;
}
.poster-desc {
  font-size: 26rpx;
  font-weight: 700;
  color: #1f2937;
  margin-top: 8rpx;
  line-height: 1.35;
}
</style>

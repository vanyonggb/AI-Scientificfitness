<script setup lang="ts">
import { onLaunch } from '@dcloudio/uni-app'

onLaunch(() => {
  console.log('SciFit 科学健身小程序启动')
})
</script>

<style lang="scss">
/* #ifdef MP-WEIXIN */
@import "./wxcomponents/vant/common/index.wxss";
/* #endif */

page {
  background-color: #f5f5f7;
  color: #1d1d1f;
  font-family: -apple-system, BlinkMacSystemFont, 'SF Pro Display', 'SF Pro Text', 'PingFang SC', 'Helvetica Neue', sans-serif;
  font-size: 28rpx;
  line-height: 1.45;
  -webkit-font-smoothing: antialiased;

  /* Apple / Bento Minimalist Design Tokens + Vant Weapp Overrides */
  --bg-canvas: #f5f5f7;
  --bg-card: #ffffff;
  --text-primary: #1d1d1f;
  --text-secondary: #86868b;
  --accent-blue: #2454d6;
  --accent-soft: rgba(36, 84, 214, 0.08);
  --track-gray: #e8e8ed;

  --button-primary-background-color: #2454d6;
  --button-primary-border-color: #2454d6;
  --button-default-background-color: #ffffff;
  --button-default-border-color: rgba(0, 0, 0, 0.08);
  --button-default-color: #1d1d1f;
  --cell-background-color: #ffffff;
  --cell-active-color: #f5f5f7;
  --cell-text-color: #1d1d1f;
  --cell-label-color: #86868b;
  --cell-value-color: #2454d6;
  --cell-border-color: rgba(0, 0, 0, 0.05);
  --cell-group-background-color: #ffffff;
}

.page-wrap {
  padding: 24rpx 28rpx 140rpx;
  min-height: 100vh;
  box-sizing: border-box;
  background-color: #f5f5f7;
}

/* Core Bento Card Token */
.card,
.bento-card {
  background: #ffffff;
  border-radius: 44rpx;
  padding: 30rpx;
  margin-bottom: 24rpx;
  border: 1rpx solid rgba(0, 0, 0, 0.04);
  box-shadow: 0 8rpx 24rpx rgba(0, 0, 0, 0.03);
  box-sizing: border-box;
}

.bento-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 24rpx;
}

.bento-grid .bento-card {
  margin-bottom: 0;
}

.span-2 {
  grid-column: span 2;
}

.row-span-2 {
  grid-row: span 2;
}

.page-heading {
  font-size: 52rpx;
  font-weight: 700;
  color: #1d1d1f;
  letter-spacing: -1rpx;
  line-height: 1.15;
}

.card-title {
  font-size: 30rpx;
  font-weight: 700;
  color: #1d1d1f;
  letter-spacing: -0.4rpx;
  margin-bottom: 14rpx;
}

.metric-num {
  font-size: 56rpx;
  font-weight: 700;
  color: #1d1d1f;
  letter-spacing: -1.5rpx;
  line-height: 1.1;
  font-variant-numeric: tabular-nums;
}

.micro-label,
.sub-text {
  color: #86868b;
  font-size: 23rpx;
  font-weight: 400;
}

.badge {
  display: inline-flex;
  align-items: center;
  white-space: nowrap;
  flex-shrink: 0;
  padding: 6rpx 18rpx;
  border-radius: 999rpx;
  font-size: 20rpx;
  font-weight: 600;
  letter-spacing: 0.4rpx;
  background: #2454d6;
  color: #ffffff;
}

.badge-soft {
  display: inline-flex;
  align-items: center;
  white-space: nowrap;
  flex-shrink: 0;
  padding: 6rpx 16rpx;
  border-radius: 999rpx;
  font-size: 21rpx;
  font-weight: 600;
  background: rgba(36, 84, 214, 0.08);
  color: #2454d6;
}

.btn-primary {
  background: #2454d6;
  color: #ffffff;
  border: none;
  border-radius: 999rpx;
  font-size: 27rpx;
  font-weight: 600;
  padding: 20rpx 32rpx;
  text-align: center;
}

.btn-secondary {
  background: #f5f5f7;
  color: #1d1d1f;
  border: 1rpx solid rgba(0, 0, 0, 0.06);
  border-radius: 999rpx;
  font-size: 24rpx;
  font-weight: 600;
  padding: 12rpx 26rpx;
  text-align: center;
}
</style>

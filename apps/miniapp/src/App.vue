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
  background-color: #f5f7fa;
  color: #1f2937;
  font-family: -apple-system, BlinkMacSystemFont, 'PingFang SC', 'Helvetica Neue', sans-serif;
  font-size: 28rpx;
  line-height: 1.5;

  /* Vant Weapp 清爽紫绿浅色主题变量 */
  --button-primary-background-color: #6c5ce7;
  --button-primary-border-color: #6c5ce7;
  --button-default-background-color: #ffffff;
  --button-default-border-color: #e5e7eb;
  --button-default-color: #374151;
  --cell-background-color: #ffffff;
  --cell-active-color: #f3f4f6;
  --cell-text-color: #1f2937;
  --cell-label-color: #6b7280;
  --cell-value-color: #10b981;
  --cell-border-color: #f1f5f9;
  --cell-group-background-color: #ffffff;
}

.page-wrap {
  padding: 24rpx 28rpx 120rpx;
  min-height: 100vh;
  box-sizing: border-box;
  background: linear-gradient(180deg, #ede9fe 0%, #f5f7fa 240rpx, #f5f7fa 100%);
}

.card {
  background: #ffffff;
  border-radius: 28rpx;
  padding: 28rpx;
  margin-bottom: 24rpx;
  box-shadow: 0 8rpx 28rpx rgba(15, 23, 42, 0.04);
}

.card-title {
  font-size: 32rpx;
  font-weight: 700;
  color: #111827;
  margin-bottom: 16rpx;
}

.sub-text {
  color: #6b7280;
  font-size: 24rpx;
}

.badge {
  display: inline-flex;
  align-items: center;
  white-space: nowrap;
  flex-shrink: 0;
  padding: 6rpx 16rpx;
  border-radius: 999rpx;
  font-size: 22rpx;
  font-weight: 600;
  background: #f3f0ff;
  color: #6c5ce7;
}

.btn-primary {
  background: linear-gradient(135deg, #7c5cff, #6c5ce7);
  color: #ffffff;
  border: none;
  border-radius: 999rpx;
  font-size: 28rpx;
  font-weight: 600;
  padding: 20rpx 32rpx;
  text-align: center;
}

.btn-secondary {
  background: #ffffff;
  color: #10b981;
  border: 1px solid #10b981;
  border-radius: 999rpx;
  font-size: 24rpx;
  padding: 10rpx 26rpx;
  text-align: center;
}
</style>

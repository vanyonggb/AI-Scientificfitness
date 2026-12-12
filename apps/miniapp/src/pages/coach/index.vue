<template>
  <view class="page-wrap coach-page">
    <!-- Quick Prompt Chips (Gym + Home) -->
    <view class="card">
      <view class="card-title">科学教练快捷提问（RAG + 工具调用）</view>
      <view class="chip-wrap">
        <view
          v-for="(q, idx) in quickPrompts"
          :key="idx"
          class="prompt-chip"
          @click="sendMessage(q)"
        >
          {{ q }}
        </view>
      </view>
    </view>

    <!-- Chat History -->
    <view class="chat-list">
      <view
        v-for="(m, idx) in messages"
        :key="idx"
        :class="['msg-card', m.role === 'user' ? 'msg-user' : 'msg-ai']"
      >
        <view class="msg-role">
          {{ m.role === 'user' ? '我' : 'SciFit AI 科学教练' }}
          <text v-if="m.mode" class="mode-tag">
            {{ m.mode === 'llm_rag_agent' ? 'LLM+RAG' : '本地RAG引擎' }}
          </text>
        </view>

        <!-- Agent Tool Call Traces -->
        <view v-if="m.tool_calls && m.tool_calls.length" class="tool-row">
          <text v-for="(tc, ti) in m.tool_calls" :key="ti" class="tool-pill">
            ⚙ {{ formatToolName(tc.tool) }}
          </text>
        </view>

        <text class="msg-text" selectable>{{ formatDisplayText(m.content) }}</text>

        <!-- Actionable Plan Draft Card -->
        <view v-if="m.plan_draft" class="plan-draft-box">
          <view class="draft-title">📋 {{ m.plan_draft.name }}</view>
          <view class="sub-text" style="margin-bottom: 14rpx;">
            {{ m.plan_draft.days?.length || 0 }} 个训练日 · 支持一键导入并启用
          </view>
          <view class="btn-primary" style="padding: 14rpx 20rpx; font-size: 26rpx;" @click="importDraft(m.plan_draft)">
            一键导入我的计划
          </view>
        </view>

        <!-- RAG Evidence Citations -->
        <view v-if="m.citations && m.citations.length" class="citation-box">
          <view class="citation-head">📚 循证知识库引用（RAG）</view>
          <view v-for="(c, ci) in m.citations" :key="ci" class="citation-item">
            <text class="citation-title">{{ ci + 1 }}. {{ c.title }}</text>
            <text class="sub-text">（{{ c.source }} · 相关度 {{ Math.round(c.score * 100) }}%）</text>
          </view>
        </view>
      </view>
    </view>

    <!-- Bottom Input Dock -->
    <view class="input-dock">
      <input
        v-model="inputText"
        class="chat-input"
        placeholder="问训练计划、瓶颈突破、营养热量或伤病替代..."
        confirm-type="send"
        @confirm="sendMessage()"
      />
      <view class="send-btn" @click="sendMessage()">
        {{ sending ? '...' : '发送' }}
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { api } from '@/api/client'
import { useFitnessStore } from '@/stores/fitness'

const store = useFitnessStore()
const inputText = ref('')
const sending = ref(false)
const messages = ref<any[]>([])

const quickPrompts = [
  '家里只有一对哑铃，帮我安排 4 天减脂塑形计划',
  '减脂期每天吃多少热量和蛋白质不掉肌肉？',
  '帮我复盘本周各肌群有效组数是否合理',
  '右肩不舒服，卧推有什么替代动作？',
]

const toolNameMap: Record<string, string> = {
  get_user_fitness_profile: '读取身体档案',
  get_recent_training_summary: '分析近期训练容量',
  search_exercise_library: '检索科学动作库',
  calculate_nutrition_targets: '计算TDEE与营养素',
  generate_workout_plan_draft: '生成结构化训练计划',
}

function formatToolName(name: string) {
  return toolNameMap[name] || name
}

function formatDisplayText(raw: string) {
  if (!raw) return ''
  return raw
    .replace(/^###\s+/gm, '▸ ')
    .replace(/\*\*(.*?)\*\*/g, '$1')
}

onShow(async () => {
  try {
    const hist = await api.coachHistory()
    if (hist.length > 0) {
      messages.value = hist
    } else if (messages.value.length === 0) {
      messages.value = [
        {
          role: 'assistant',
          content:
            '你好！我是基于循证运动科学知识库（RAG）与个人数据工具调用（Agent）的 AI 科学健身教练。\n无论你在商业健身房增肌/力量举，还是居家哑铃减脂塑形，都可以直接向我提问！',
          citations: [],
          tool_calls: [],
        },
      ]
    }
  } catch {
    // offline fallback
  }
})

async function sendMessage(preset?: string) {
  const text = (preset ?? inputText.value).trim()
  if (!text || sending.value) return
  inputText.value = ''
  messages.value.push({ role: 'user', content: text })
  sending.value = true
  try {
    const res = await api.coachChat(text)
    messages.value.push({
      role: 'assistant',
      mode: res.mode,
      content: res.reply,
      citations: res.citations || [],
      tool_calls: res.tool_calls || [],
      plan_draft: res.plan_draft || null,
    })
  } catch (e: any) {
    messages.value.push({
      role: 'assistant',
      content: '暂时无法连接到后端 RAG 服务，请确认 FastAPI 服务已启动。',
    })
  } finally {
    sending.value = false
  }
}

async function importDraft(draft: any) {
  try {
    const payload = {
      name: draft.name,
      description: draft.description || '',
      goal: draft.goal || 'hypertrophy',
      scene: draft.scene || 'gym',
      level: draft.level || 'beginner',
      days_per_week: draft.days_per_week || draft.days?.length || 3,
      is_active: true,
      days: (draft.days || []).map((d: any) => ({
        day_order: d.day_order,
        title: d.title,
        focus_muscles: d.focus_muscles || [],
        exercises: (d.exercises || []).map((ex: any) => ({
          exercise_id: ex.exercise_id,
          exercise_order: ex.exercise_order,
          target_sets: ex.target_sets,
          target_reps: ex.target_reps,
          target_rpe: ex.target_rpe,
          rest_seconds: ex.rest_seconds,
        })),
      })),
    }
    await api.createPlan(payload)
    await store.fetchBootstrap()
    uni.showToast({ title: '已导入并设为当前计划', icon: 'success' })
  } catch {
    uni.showToast({ title: '导入失败，请稍后重试', icon: 'none' })
  }
}
</script>

<style scoped lang="scss">
.coach-page {
  padding-bottom: 220rpx;
}
.chip-wrap {
  display: flex;
  flex-wrap: wrap;
  gap: 12rpx;
}
.prompt-chip {
  background: #f5f5f7;
  border: 1rpx solid rgba(0, 0, 0, 0.05);
  color: #1d1d1f;
  padding: 12rpx 20rpx;
  border-radius: 999rpx;
  font-size: 23rpx;
  font-weight: 500;
}
.chat-list {
  display: flex;
  flex-direction: column;
  gap: 20rpx;
}
.msg-card {
  border-radius: 36rpx;
  padding: 26rpx;
  border: 1rpx solid rgba(0, 0, 0, 0.04);
  box-shadow: 0 8rpx 24rpx rgba(0, 0, 0, 0.03);
}
.msg-user {
  background: #2454d6;
  color: #ffffff;
  align-self: flex-end;
  max-width: 86%;
}
.msg-user .msg-role,
.msg-user .msg-text {
  color: #ffffff;
}
.msg-ai {
  background: #ffffff;
}
.msg-role {
  font-size: 22rpx;
  color: #86868b;
  margin-bottom: 10rpx;
  display: flex;
  align-items: center;
  gap: 12rpx;
}
.mode-tag {
  background: rgba(36, 84, 214, 0.08);
  color: #2454d6;
  padding: 2rpx 12rpx;
  border-radius: 999rpx;
  font-weight: 600;
}
.msg-text {
  white-space: pre-wrap;
  color: #1d1d1f;
  font-size: 27rpx;
}
.tool-row {
  display: flex;
  flex-wrap: wrap;
  gap: 8rpx;
  margin-bottom: 12rpx;
}
.tool-pill {
  font-size: 20rpx;
  padding: 4rpx 14rpx;
  border-radius: 999rpx;
  background: #f5f5f7;
  color: #1d1d1f;
  font-weight: 500;
}
.plan-draft-box {
  margin-top: 18rpx;
  background: #f5f5f7;
  border: 1rpx solid rgba(0, 0, 0, 0.05);
  border-radius: 28rpx;
  padding: 22rpx;
}
.draft-title {
  font-weight: 700;
  color: #1d1d1f;
  margin-bottom: 6rpx;
}
.citation-box {
  margin-top: 18rpx;
  padding-top: 14rpx;
  border-top: 1rpx solid rgba(0, 0, 0, 0.06);
}
.citation-head {
  font-size: 22rpx;
  color: #2454d6;
  font-weight: 600;
  margin-bottom: 8rpx;
}
.citation-item {
  font-size: 22rpx;
  color: #86868b;
  margin-bottom: 4rpx;
}
.citation-title {
  font-weight: 600;
  color: #1d1d1f;
}
.input-dock {
  position: fixed;
  left: 0;
  right: 0;
  bottom: var(--window-bottom, 0px);
  z-index: 20;
  background: rgba(255, 255, 255, 0.96);
  border-top: 1rpx solid rgba(0, 0, 0, 0.06);
  padding: 16rpx 24rpx 20rpx;
  display: flex;
  gap: 16rpx;
  align-items: center;
}
.chat-input {
  flex: 1;
  background: #f5f5f7;
  border-radius: 999rpx;
  padding: 16rpx 24rpx;
  color: #1d1d1f;
  font-size: 26rpx;
}
.send-btn {
  background: #2454d6;
  color: #ffffff;
  font-weight: 600;
  padding: 16rpx 28rpx;
  border-radius: 999rpx;
  font-size: 26rpx;
}
</style>

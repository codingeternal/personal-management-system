<template>
  <div class="finance-mentor">
    <section class="mentor-shell">
      <header class="mentor-header">
        <div>
          <div class="eyebrow">MiniMax 2.7</div>
          <h1>财经教练</h1>
        </div>
        <div class="model-pill">{{ model }}</div>
      </header>

      <div class="lesson-grid">
        <article class="lesson-panel">
          <div class="panel-top">
            <span>Day {{ lesson.day }}</span>
            <button class="ghost-btn" @click="loadToday" :disabled="loading">刷新</button>
          </div>
          <h2>{{ lesson.title }}</h2>
          <p class="conclusion">{{ lesson.conclusion }}</p>

          <div class="lesson-block">
            <h3>生活化解释</h3>
            <p>{{ lesson.analogy }}</p>
          </div>

          <div class="lesson-block">
            <h3>今日练习</h3>
            <p>{{ lesson.practice }}</p>
          </div>

          <div class="review-list">
            <h3>3句复盘</h3>
            <ol>
              <li v-for="item in lesson.review" :key="item">{{ item }}</li>
            </ol>
          </div>

          <textarea
            v-model="reviewText"
            class="review-input"
            rows="4"
            placeholder="写下今天的3句复盘"
          ></textarea>

          <button class="primary-btn" @click="completeLesson" :disabled="loading || completing">
            {{ completing ? '记录中...' : '完成今日日课' }}
          </button>
        </article>

        <article class="chat-panel">
          <div class="quick-actions">
            <button @click="askQuick('用最简单的话讲今天这节课')" :disabled="loading">简单讲</button>
            <button @click="askQuick('这节课有哪些专业词？请解释')" :disabled="loading">解释词</button>
            <button @click="askQuick('给我一个5分钟小练习')" :disabled="loading">小练习</button>
          </div>

          <div ref="messagesRef" class="messages">
            <div v-for="(msg, index) in messages" :key="index" :class="['message', msg.role]">
              <div class="message-label">{{ msg.role === 'user' ? '我' : '财经教练' }}</div>
              <div class="bubble">{{ msg.content }}</div>
            </div>
            <div v-if="loading" class="message assistant">
              <div class="message-label">财经教练</div>
              <div class="bubble">MiniMax 2.7 思考中...</div>
            </div>
          </div>

          <div class="input-row">
            <textarea
              v-model="input"
              class="question-input"
              rows="2"
              placeholder="问一个简单财经问题"
              @keydown.enter.exact.prevent="sendMessage"
            ></textarea>
            <button class="send-btn" @click="sendMessage" :disabled="loading || !input.trim()">
              发送
            </button>
          </div>
        </article>
      </div>
    </section>
  </div>
</template>

<script setup>
import { nextTick, onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'
import api from '../../api/axios'

const model = ref('minimax2.7')
const lesson = ref({
  day: 1,
  title: '',
  conclusion: '',
  analogy: '',
  practice: '',
  review: []
})
const input = ref('')
const reviewText = ref('')
const loading = ref(false)
const completing = ref(false)
const messages = ref([])
const messagesRef = ref(null)

const scrollToBottom = () => {
  nextTick(() => {
    if (messagesRef.value) {
      messagesRef.value.scrollTop = messagesRef.value.scrollHeight
    }
  })
}

const loadToday = async () => {
  const { data } = await api.get('/api/finance-mentor/today')
  lesson.value = data.lesson
  model.value = data.model
}

const askQuick = (text) => {
  input.value = text
  sendMessage()
}

const sendMessage = async () => {
  const text = input.value.trim()
  if (!text || loading.value) return

  messages.value.push({ role: 'user', content: text })
  input.value = ''
  loading.value = true
  scrollToBottom()

  try {
    const { data } = await api.post('/api/finance-mentor/chat', {
      message: text,
      lesson_day: lesson.value.day
    }, { timeout: 120000 })
    model.value = data.model
    messages.value.push({
      role: 'assistant',
      content: data.reply || '没有返回内容'
    })
    if (!data.success) {
      ElMessage.warning('MiniMax 返回了错误信息')
    }
  } catch (error) {
    messages.value.push({
      role: 'assistant',
      content: error.userMessage || '请求失败，请稍后重试'
    })
  } finally {
    loading.value = false
    scrollToBottom()
  }
}

const completeLesson = async () => {
  completing.value = true
  try {
    await api.post('/api/finance-mentor/complete', {
      day: lesson.value.day,
      title: lesson.value.title,
      review: reviewText.value,
      hours: 0.25
    })
    ElMessage.success('已记录到学习管理')
  } catch (error) {
    ElMessage.error(error.userMessage || '记录失败')
  } finally {
    completing.value = false
  }
}

onMounted(async () => {
  await loadToday()
  messages.value.push({
    role: 'assistant',
    content: `今天是 Day ${lesson.value.day}：${lesson.value.title}\n${lesson.value.conclusion}`
  })
})
</script>

<style scoped>
.finance-mentor {
  min-height: calc(100vh - 100px);
  padding: 20px;
}

.mentor-shell {
  max-width: 1180px;
  margin: 0 auto;
}

.mentor-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
  margin-bottom: 18px;
}

.eyebrow {
  color: #22c55e;
  font-size: 12px;
  font-weight: 700;
  text-transform: uppercase;
}

.mentor-header h1 {
  margin: 4px 0 0;
  color: var(--text-primary);
  font-size: 28px;
}

.model-pill {
  border: 1px solid rgba(34, 197, 94, 0.45);
  color: #86efac;
  background: rgba(22, 101, 52, 0.22);
  padding: 8px 12px;
  border-radius: 8px;
  font-size: 13px;
  font-weight: 700;
}

.lesson-grid {
  display: grid;
  grid-template-columns: minmax(320px, 0.9fr) minmax(420px, 1.25fr);
  gap: 16px;
  align-items: stretch;
}

.lesson-panel,
.chat-panel {
  border: 1px solid rgba(34, 197, 94, 0.22);
  background: rgba(15, 23, 42, 0.78);
  border-radius: 8px;
  padding: 18px;
}

.panel-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  color: #86efac;
  font-weight: 700;
  font-size: 13px;
}

.lesson-panel h2 {
  margin: 12px 0;
  color: #f8fafc;
  font-size: 24px;
}

.conclusion {
  color: #d1fae5;
  font-size: 16px;
  line-height: 1.7;
  margin: 0 0 16px;
}

.lesson-block,
.review-list {
  border-top: 1px solid rgba(148, 163, 184, 0.18);
  padding-top: 14px;
  margin-top: 14px;
}

.lesson-block h3,
.review-list h3 {
  color: #86efac;
  font-size: 14px;
  margin: 0 0 8px;
}

.lesson-block p,
.review-list li {
  color: #cbd5e1;
  line-height: 1.7;
}

.review-list ol {
  margin: 0;
  padding-left: 20px;
}

.review-input,
.question-input {
  width: 100%;
  box-sizing: border-box;
  resize: vertical;
  background: rgba(2, 6, 23, 0.55);
  color: #e2e8f0;
  border: 1px solid rgba(34, 197, 94, 0.28);
  border-radius: 8px;
  padding: 12px;
  outline: none;
  font: inherit;
  line-height: 1.6;
}

.review-input {
  margin-top: 16px;
}

.review-input:focus,
.question-input:focus {
  border-color: #22c55e;
}

.primary-btn,
.send-btn,
.ghost-btn,
.quick-actions button {
  border: 1px solid rgba(34, 197, 94, 0.35);
  border-radius: 8px;
  cursor: pointer;
  color: #ecfdf5;
  background: rgba(22, 101, 52, 0.35);
  transition: transform 0.16s ease, background 0.16s ease;
}

.primary-btn {
  width: 100%;
  margin-top: 12px;
  padding: 12px;
  font-weight: 700;
}

.ghost-btn {
  padding: 6px 10px;
  font-size: 12px;
}

.quick-actions {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
  margin-bottom: 12px;
}

.quick-actions button {
  padding: 8px 10px;
}

.primary-btn:hover:not(:disabled),
.send-btn:hover:not(:disabled),
.ghost-btn:hover:not(:disabled),
.quick-actions button:hover:not(:disabled) {
  background: rgba(34, 197, 94, 0.48);
  transform: translateY(-1px);
}

button:disabled {
  opacity: 0.55;
  cursor: not-allowed;
}

.chat-panel {
  display: flex;
  flex-direction: column;
  min-height: 620px;
}

.messages {
  flex: 1;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 12px;
  padding-right: 4px;
}

.message {
  max-width: 88%;
}

.message.user {
  align-self: flex-end;
}

.message.assistant {
  align-self: flex-start;
}

.message-label {
  color: #86efac;
  font-size: 12px;
  margin: 0 0 4px 4px;
}

.bubble {
  white-space: pre-wrap;
  word-break: break-word;
  border: 1px solid rgba(148, 163, 184, 0.2);
  background: rgba(2, 6, 23, 0.46);
  color: #e2e8f0;
  padding: 12px 14px;
  border-radius: 8px;
  line-height: 1.75;
}

.message.user .bubble {
  background: rgba(34, 197, 94, 0.22);
  border-color: rgba(34, 197, 94, 0.35);
}

.input-row {
  display: grid;
  grid-template-columns: 1fr 76px;
  gap: 10px;
  margin-top: 12px;
  align-items: stretch;
}

.send-btn {
  font-weight: 700;
}

@media (max-width: 900px) {
  .finance-mentor {
    padding: 10px;
  }

  .lesson-grid {
    grid-template-columns: 1fr;
  }

  .mentor-header {
    align-items: flex-start;
    flex-direction: column;
  }

  .chat-panel {
    min-height: 560px;
  }

  .input-row {
    grid-template-columns: 1fr;
  }
}
</style>

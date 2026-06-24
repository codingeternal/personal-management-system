<template>
  <div class="sage-chat">
    <!-- Header -->
    <div class="chat-header">
      <svg class="sage-icon" viewBox="0 0 40 40" fill="none">
        <circle cx="20" cy="20" r="18" stroke="url(#sageGrad)" stroke-width="2"/>
        <path d="M14 16c0-2 2-4 6-4s6 2 6 4M10 28c0-4 4-8 10-8s10 4 10 8" stroke="url(#sageGrad)" stroke-width="2" stroke-linecap="round"/>
        <circle cx="20" cy="24" r="2" fill="#ffd700"/>
        <defs>
          <linearGradient id="sageGrad" x1="0" y1="0" x2="40" y2="40">
            <stop offset="0%" stop-color="#ffd700"/>
            <stop offset="100%" stop-color="#ff8c00"/>
          </linearGradient>
        </defs>
      </svg>
      <div class="header-info">
        <h3>智者对话</h3>
        <span class="status">
          <span class="status-dot"></span>
          与智者蒸馏对话
        </span>
      </div>
      <button class="clear-btn" @click="clearHistory" title="清除对话记录">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <polyline points="3,6 5,6 21,6"/>
          <path d="M19 6v14a2 2 0 01-2 2H7a2 2 0 01-2-2V6m3 0V4a2 2 0 012-2h4a2 2 0 012 2v2"/>
        </svg>
      </button>
    </div>

    <!-- Sage Selection -->
    <div class="sage-selection">
      <div class="sage-label">选择智者：</div>
      <div class="sage-chips">
        <div
          v-for="sage in availableSages"
          :key="sage.key"
          :class="['sage-chip', { selected: selectedSages.includes(sage.key) }]"
          @click="toggleSage(sage.key)"
        >
          <span class="sage-chip-name">{{ sage.name_cn }}</span>
          <span class="sage-chip-en">{{ sage.name }}</span>
        </div>
      </div>
    </div>

    <!-- Messages -->
    <div class="messages-area" ref="messagesRef">
      <div v-if="messages.length === 0" class="empty-state">
        <p>选择你感兴趣的智者，开始对话</p>
        <p class="empty-hint">纳瓦尔、芒格、巴菲特等智者的智慧等你来探索</p>
      </div>

      <div
        v-for="(msg, index) in messages"
        :key="index"
        :class="['message-item', msg.role]"
      >
        <div v-if="msg.role === 'user'" class="user-avatar">
          <svg viewBox="0 0 24 24" fill="none">
            <circle cx="12" cy="8" r="4" stroke="currentColor" stroke-width="2"/>
            <path d="M4 20c0-4 4-6 8-6s8 2 8 6" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
          </svg>
        </div>

        <div v-if="msg.role === 'sage'" class="sage-avatar">
          <div class="sage-avatar-inner">{{ getSageInitial(msg.sage_key) }}</div>
        </div>

        <div class="message-content">
          <div v-if="msg.role === 'sage'" class="sage-name-tag">
            {{ msg.sage_name }}
          </div>
          <div class="message-bubble" :class="{ multi: msg.role === 'sage' && multiSageResponses }">
            {{ msg.content }}
          </div>
        </div>
      </div>

      <div v-if="loading" class="message-item sage">
        <div class="sage-avatar">
          <div class="sage-avatar-inner">...</div>
        </div>
        <div class="message-content">
          <div class="sage-name-tag">智者回应中...</div>
          <div class="message-bubble loading">
            <span class="dot"></span>
            <span class="dot"></span>
            <span class="dot"></span>
          </div>
        </div>
      </div>
    </div>

    <!-- Input Area -->
    <div class="input-area">
      <input
        v-model="inputMessage"
        type="text"
        placeholder="向智者提问..."
        class="message-input"
        @keyup.enter="sendMessage"
        :disabled="loading || selectedSages.length === 0"
      />
      <button
        class="send-btn"
        @click="sendMessage"
        :disabled="loading || !inputMessage.trim() || selectedSages.length === 0"
      >
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <line x1="22" y1="2" x2="11" y2="13"/>
          <polygon points="22,2 15,22 11,13 2,9"/>
        </svg>
      </button>
    </div>
  </div>
</template>

<script setup>
import { ref, nextTick, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import api from '../../api/axios'

const messagesRef = ref(null)
const inputMessage = ref('')
const loading = ref(false)
const messages = ref([])
const availableSages = ref([])
const selectedSages = ref(['naval', 'munger'])

const STORAGE_KEY = 'sage_chat_messages'

const loadMessages = () => {
  try {
    const saved = localStorage.getItem(STORAGE_KEY)
    if (saved) {
      return JSON.parse(saved)
    }
  } catch (e) {
    console.warn('Failed to load messages from localStorage')
  }
  return []
}

const saveMessages = (msgs) => {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(msgs))
  } catch (e) {
    console.warn('Failed to save messages to localStorage')
  }
}

const loadSages = async () => {
  try {
    const response = await api.get('/api/sage/sages')
    availableSages.value = response.data.sages
  } catch (error) {
    console.error('Failed to load sages:', error)
  }
}

const toggleSage = (sageKey) => {
  const idx = selectedSages.value.indexOf(sageKey)
  if (idx === -1) {
    if (selectedSages.value.length < 3) {
      selectedSages.value.push(sageKey)
    } else {
      ElMessage.warning('最多选择3位智者')
    }
  } else {
    if (selectedSages.value.length > 1) {
      selectedSages.value.splice(idx, 1)
    } else {
      ElMessage.warning('至少选择一位智者')
    }
  }
}

const getSageInitial = (sageKey) => {
  const initials = { naval: '纳', munger: '芒', buffett: '巴', taleb: '塔', socrates: '苏', seneca: '塞' }
  return initials[sageKey] || '?'
}

const clearHistory = () => {
  messages.value = []
  saveMessages([])
}

const scrollToBottom = () => {
  nextTick(() => {
    if (messagesRef.value) {
      messagesRef.value.scrollTop = messagesRef.value.scrollHeight
    }
  })
}

const getResponseMessage = (response) => {
  const message = (response?.message || '').trim()
  if (message) return message
  if (response?.success === false) return 'AI 服务暂时没有返回具体错误，请稍后重试'
  return '暂无回复'
}

const sendMessage = async () => {
  if (!inputMessage.value.trim() || loading.value || selectedSages.value.length === 0) return

  const userMsg = inputMessage.value.trim()

  // Add user message
  messages.value.push({
    role: 'user',
    content: userMsg
  })
  saveMessages(messages.value)

  inputMessage.value = ''
  loading.value = true
  scrollToBottom()

  try {
    const response = await api.post('/api/sage/chat', {
      message: userMsg,
      sage_names: selectedSages.value
    }, {
      timeout: 120000
    })

    const data = response.data

    if (data.success && data.responses) {
      // Add sage responses
      const multiSageResponses = data.responses.length > 1
      data.responses.forEach(r => {
        messages.value.push({
          role: 'sage',
          sage_key: r.sage_key,
          sage_name: r.sage,
          content: getResponseMessage(r),
          multi: multiSageResponses
        })
      })
    } else {
      const failedResponses = Array.isArray(data.responses) ? data.responses : []
      const errorText = failedResponses.length
        ? failedResponses.map(r => `${r.sage || '系统'}：${getResponseMessage(r)}`).join('\n')
        : (data.summary || '获取智者回复失败')
      messages.value.push({
        role: 'sage',
        sage_key: 'system',
        sage_name: '系统',
        content: errorText
      })
    }
    saveMessages(messages.value)

  } catch (error) {
    const message = error.code === 'ECONNABORTED'
      ? '智者思考时间较长，请稍后重试，或减少同时对话的智者数量'
      : (error.userMessage || error.response?.data?.message || '未知错误')
    messages.value.push({
      role: 'sage',
      sage_key: 'system',
      sage_name: '系统',
      content: '发生错误: ' + message
    })
    saveMessages(messages.value)
    ElMessage.error({ message, offset: 80 })
  } finally {
    loading.value = false
    scrollToBottom()
  }
}

onMounted(async () => {
  messages.value = loadMessages()
  await loadSages()
})
</script>

<style scoped>
.sage-chat {
  display: flex;
  flex-direction: column;
  height: calc(100vh - 100px);
  background: rgba(15, 23, 42, 0.6);
  border: 1px solid rgba(255, 215, 0, 0.2);
  border-radius: 12px;
  overflow: hidden;
}

.chat-header {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 16px 20px;
  background: rgba(10, 14, 26, 0.8);
  border-bottom: 1px solid rgba(255, 215, 0, 0.2);
}

.sage-icon {
  width: 40px;
  height: 40px;
}

.header-info h3 {
  margin: 0;
  font-size: 16px;
  font-weight: 600;
  color: #ffd700;
  font-family: 'Georgia', serif;
  letter-spacing: 1px;
}

.status {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  color: #ffd700;
}

.clear-btn {
  margin-left: auto;
  padding: 8px;
  background: rgba(255, 215, 0, 0.1);
  border: 1px solid rgba(255, 215, 0, 0.3);
  border-radius: 8px;
  color: #ffd700;
  cursor: pointer;
  transition: all 0.2s;
}

.clear-btn:hover {
  background: rgba(255, 215, 0, 0.2);
}

.clear-btn svg {
  width: 16px;
  height: 16px;
}

.status-dot {
  width: 8px;
  height: 8px;
  background: #ffd700;
  border-radius: 50%;
  animation: pulse 2s infinite;
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}

.sage-selection {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 20px;
  background: rgba(10, 14, 26, 0.6);
  border-bottom: 1px solid rgba(255, 215, 0, 0.1);
  flex-wrap: wrap;
}

.sage-label {
  font-size: 13px;
  color: #a0a0a0;
}

.sage-chips {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}

.sage-chip {
  padding: 6px 12px;
  border-radius: 16px;
  background: rgba(255, 215, 0, 0.1);
  border: 1px solid rgba(255, 215, 0, 0.2);
  color: #ffd700;
  cursor: pointer;
  transition: all 0.2s;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 2px;
}

.sage-chip:hover {
  background: rgba(255, 215, 0, 0.2);
}

.sage-chip.selected {
  background: rgba(255, 215, 0, 0.3);
  border-color: #ffd700;
  box-shadow: 0 0 8px rgba(255, 215, 0, 0.3);
}

.sage-chip-name {
  font-size: 13px;
  font-weight: 500;
}

.sage-chip-en {
  font-size: 10px;
  color: #a0a0a0;
  font-family: 'Georgia', serif;
}

.messages-area {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.empty-state {
  text-align: center;
  padding: 60px 20px;
  color: #a0a0a0;
}

.empty-state p {
  margin: 0 0 12px 0;
  font-size: 15px;
}

.empty-hint {
  font-size: 12px;
  color: #707070;
}

.message-item {
  display: flex;
  gap: 12px;
  max-width: 85%;
}

.message-item.user {
  align-self: flex-end;
  flex-direction: row-reverse;
}

.message-item.sage {
  align-self: flex-start;
}

.user-avatar, .sage-avatar {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.user-avatar {
  background: linear-gradient(135deg, #ffd700, #ff8c00);
  color: #1a1a1a;
}

.sage-avatar {
  background: linear-gradient(135deg, #1a1a2e, #2d2d44);
  border: 1px solid rgba(255, 215, 0, 0.4);
}

.sage-avatar-inner {
  font-size: 14px;
  font-weight: 600;
  color: #ffd700;
}

.user-avatar svg {
  width: 20px;
  height: 20px;
}

.message-content {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.sage-name-tag {
  font-size: 11px;
  color: #ffd700;
  font-weight: 500;
  padding-left: 4px;
}

.message-bubble {
  padding: 12px 16px;
  border-radius: 16px;
  line-height: 1.7;
  white-space: pre-wrap;
  word-break: break-word;
  font-size: 14px;
}

.message-item.user .message-bubble {
  background: linear-gradient(135deg, rgba(255, 215, 0, 0.3), rgba(255, 140, 0, 0.3));
  border: 1px solid rgba(255, 215, 0, 0.4);
  color: #e2e8f0;
  border-bottom-right-radius: 4px;
}

.message-item.sage .message-bubble {
  background: rgba(15, 23, 42, 0.8);
  border: 1px solid rgba(255, 215, 0, 0.2);
  color: #e2e8f0;
  border-bottom-left-radius: 4px;
}

.message-bubble.loading {
  display: flex;
  gap: 6px;
  padding: 16px 20px;
}

.dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #ffd700;
  animation: typing 1.4s infinite;
}

.dot:nth-child(2) { animation-delay: 0.2s; }
.dot:nth-child(3) { animation-delay: 0.4s; }

@keyframes typing {
  0%, 60%, 100% { transform: translateY(0); opacity: 0.5; }
  30% { transform: translateY(-6px); opacity: 1; }
}

.input-area {
  display: flex;
  gap: 12px;
  padding: 16px 20px;
  background: rgba(10, 14, 26, 0.8);
  border-top: 1px solid rgba(255, 215, 0, 0.2);
  align-items: center;
}

.send-btn {
  width: 42px;
  height: 42px;
  border-radius: 50%;
  border: none;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.2s;
  background: linear-gradient(135deg, #ffd700, #ff8c00);
  color: #1a1a1a;
}

.send-btn:hover:not(:disabled) {
  transform: scale(1.05);
  box-shadow: 0 0 20px rgba(255, 215, 0, 0.4);
}

.send-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
  transform: none;
}

.send-btn svg {
  width: 20px;
  height: 20px;
}

.message-input {
  flex: 1;
  height: 42px;
  padding: 0 18px;
  background: rgba(15, 23, 42, 0.8);
  border: 1px solid rgba(255, 215, 0, 0.3);
  border-radius: 21px;
  color: #e2e8f0;
  font-size: 14px;
  outline: none;
  transition: border-color 0.2s;
}

.message-input::placeholder {
  color: #8b9dc3;
}

.message-input:focus {
  border-color: #ffd700;
}

.message-input:disabled {
  opacity: 0.5;
}

/* Mobile Responsive */
@media (max-width: 768px) {
  .sage-chat {
    height: calc(100vh - 90px);
    border-radius: 8px;
  }

  .chat-header {
    padding: 10px 12px;
    gap: 8px;
  }

  .sage-icon {
    width: 32px;
    height: 32px;
  }

  .header-info h3 {
    font-size: 14px;
  }

  .sage-selection {
    padding: 8px 12px;
    gap: 8px;
  }

  .sage-label {
    font-size: 12px;
  }

  .sage-chip {
    padding: 4px 10px;
  }

  .sage-chip-name {
    font-size: 12px;
  }

  .sage-chip-en {
    font-size: 9px;
  }

  .messages-area {
    padding: 12px;
    gap: 12px;
  }

  .message-item {
    max-width: 92%;
    gap: 8px;
  }

  .user-avatar, .sage-avatar {
    width: 28px;
    height: 28px;
  }

  .sage-avatar-inner {
    font-size: 12px;
  }

  .message-bubble {
    padding: 8px 12px;
    font-size: 13px;
    border-radius: 12px;
  }

  .input-area {
    padding: 10px 12px;
    gap: 8px;
  }

  .send-btn {
    width: 36px;
    height: 36px;
  }

  .send-btn svg {
    width: 16px;
    height: 16px;
  }

  .message-input {
    height: 36px;
    padding: 0 12px;
    font-size: 13px;
  }
}
</style>

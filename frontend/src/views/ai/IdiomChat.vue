<template>
  <div class="ai-chat">
    <!-- Header -->
    <div class="chat-header">
      <svg class="ai-icon" viewBox="0 0 40 40" fill="none">
        <circle cx="20" cy="20" r="18" stroke="url(#idiomGrad)" stroke-width="2"/>
        <path d="M12 15h16M12 20h12M12 25h8" stroke="url(#idiomGrad)" stroke-width="2" stroke-linecap="round"/>
        <circle cx="28" cy="25" r="4" fill="#f472b6" opacity="0.8"/>
        <defs>
          <linearGradient id="idiomGrad" x1="0" y1="0" x2="40" y2="40">
            <stop offset="0%" stop-color="#f472b6"/>
            <stop offset="100%" stop-color="#7c3aed"/>
          </linearGradient>
        </defs>
      </svg>
      <div class="header-info">
        <h3>成语助手</h3>
        <span class="status">
          <span class="status-dot"></span>
          在线
        </span>
      </div>
      <div class="header-actions">
        <button class="action-btn" @click="$router.push('/idiom/quiz')" title="每日练习">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M9 11l3 3L22 4"/>
            <path d="M21 12v7a2 2 0 01-2 2H5a2 2 0 01-2-2V5a2 2 0 012-2h11"/>
          </svg>
        </button>
        <button class="action-btn" @click="$router.push('/idiom/calendar')" title="学习日历">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <rect x="3" y="4" width="18" height="18" rx="2"/>
            <line x1="16" y1="2" x2="16" y2="6"/>
            <line x1="8" y1="2" x2="8" y2="6"/>
            <line x1="3" y1="10" x2="21" y2="10"/>
          </svg>
        </button>
        <button class="action-btn" @click="startJielong" title="成语接龙">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M4 19.5A2.5 2.5 0 016.5 17H20"/>
            <path d="M6.5 2H20v20H6.5A2.5 2.5 0 014 19.5v-15A2.5 2.5 0 016.5 2z"/>
          </svg>
        </button>
        <button class="action-btn" @click="getRandomIdiom" title="随机成语">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M12 2v4M12 18v4M4.93 4.93l2.83 2.83M16.24 16.24l2.83 2.83M2 12h4M18 12h4M4.93 19.07l2.83-2.83M16.24 7.76l2.83-2.83"/>
          </svg>
        </button>
        <button class="clear-btn" @click="clearHistory" title="清除对话">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <polyline points="3,6 5,6 21,6"/>
            <path d="M19 6v14a2 2 0 01-2 2H7a2 2 0 01-2-2V6m3 0V4a2 2 0 012-2h4a2 2 0 012 2v2"/>
          </svg>
        </button>
      </div>
    </div>

    <!-- Quick Actions -->
    <div class="quick-actions" v-if="messages.length <= 1">
      <button class="quick-btn" @click="sendQuick('守正创新是什么意思')">查解释</button>
      <button class="quick-btn" @click="sendQuick('用守正创新造个句')">造句子</button>
      <button class="quick-btn" @click="$router.push('/idiom/quiz')">每日练习</button>
      <button class="quick-btn" @click="$router.push('/idiom/calendar')">学习日历</button>
      <button class="quick-btn" @click="startJielong">接龙游戏</button>
      <button class="quick-btn" @click="getRandomIdiom">随机成语</button>
    </div>

    <!-- Messages -->
    <div class="messages-area" ref="messagesRef">
      <div
        v-for="(msg, index) in messages"
        :key="index"
        :class="['message-item', msg.role]"
      >
        <div v-if="msg.role === 'assistant'" class="ai-avatar">
          <svg viewBox="0 0 24 24" fill="none">
            <circle cx="12" cy="12" r="9" stroke="currentColor" stroke-width="2"/>
            <path d="M8 14s1.5 2 4 2 4-2 4-2"/>
            <circle cx="9" cy="9" r="1" fill="currentColor"/>
            <circle cx="15" cy="9" r="1" fill="currentColor"/>
          </svg>
        </div>

        <div class="message-content">
          <div class="message-bubble">
            {{ msg.content }}
          </div>
        </div>

        <div v-if="msg.role === 'user'" class="user-avatar">
          <svg viewBox="0 0 24 24" fill="none">
            <circle cx="12" cy="8" r="4" stroke="currentColor" stroke-width="2"/>
            <path d="M4 20c0-4 4-6 8-6s8 2 8 6" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
          </svg>
        </div>
      </div>

      <div v-if="loading" class="message-item assistant">
        <div class="ai-avatar">
          <svg viewBox="0 0 24 24" fill="none">
            <circle cx="12" cy="12" r="9" stroke="currentColor" stroke-width="2"/>
            <path d="M8 14s1.5 2 4 2 4-2 4-2"/>
            <circle cx="9" cy="9" r="1" fill="currentColor"/>
            <circle cx="15" cy="9" r="1" fill="currentColor"/>
          </svg>
        </div>
        <div class="message-content">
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
        placeholder="问我成语..."
        class="message-input"
        @keyup.enter="sendMessage"
        :disabled="loading"
      />
      <button class="send-btn" @click="sendMessage" :disabled="loading || !inputMessage.trim()">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <line x1="22" y1="2" x2="11" y2="13"/>
          <polygon points="22,2 15,22 11,13 2,9"/>
        </svg>
      </button>
    </div>
  </div>
</template>

<script setup>
import { ref, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import api from '../../api/axios'

const messagesRef = ref(null)
const inputMessage = ref('')
const loading = ref(false)
const currentSession = ref(null)

const STORAGE_KEY = 'nexus_idiom_messages'

const loadMessages = () => {
  try {
    const saved = localStorage.getItem(STORAGE_KEY)
    if (saved) {
      return JSON.parse(saved)
    }
  } catch (e) {
    console.warn('Failed to load messages')
  }
  return [
    {
      role: 'assistant',
      content: '你好！我是成语学习助手 📚\n\n我可以帮你：\n• 解释成语含义和用法\n• 用成语造句\n• 玩成语接龙游戏\n• 学习成语知识\n\n有什么想了解的吗？'
    }
  ]
}

const saveMessages = (msgs) => {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(msgs))
  } catch (e) {
    console.warn('Failed to save messages')
  }
}

const messages = ref(loadMessages())

const clearHistory = () => {
  messages.value = [{
    role: 'assistant',
    content: '对话已清除！有什么想了解的吗？'
  }]
  currentSession.value = null
  saveMessages(messages.value)
}

const scrollToBottom = () => {
  nextTick(() => {
    if (messagesRef.value) {
      messagesRef.value.scrollTop = messagesRef.value.scrollHeight
    }
  })
}

const sendMessage = async () => {
  if (!inputMessage.value.trim() || loading.value) return

  const userContent = inputMessage.value.trim()

  messages.value.push({
    role: 'user',
    content: userContent
  })
  saveMessages(messages.value)

  inputMessage.value = ''
  loading.value = true
  scrollToBottom()

  try {
    const response = await api.post('/api/idiom/chat', {
      message: userContent,
      session_id: currentSession.value
    })
    const data = response.data

    // Update session if returned
    if (data.session_id) {
      currentSession.value = data.session_id
    }

    messages.value.push({
      role: 'assistant',
      content: data.reply || '收到！'
    })
    saveMessages(messages.value)
  } catch (error) {
    messages.value.push({
      role: 'assistant',
      content: '抱歉，发生了错误，请稍后重试。'
    })
    saveMessages(messages.value)
    ElMessage.error({ message: '请求失败', offset: 80 })
  } finally {
    loading.value = false
    scrollToBottom()
  }
}

const sendQuick = (text) => {
  inputMessage.value = text
  sendMessage()
}

const startJielong = async () => {
  loading.value = true
  scrollToBottom()

  try {
    const response = await api.post('/api/idiom/jielong/start')
    const data = response.data

    currentSession.value = data.session_id

    messages.value.push({
      role: 'assistant',
      content: `🎮 成语接龙开始！\n第一个成语是「${data.first_idiom}」，请提供一个以「${data.first_idiom.slice(-1)}」开头的成语。`
    })
    saveMessages(messages.value)
  } catch (error) {
    messages.value.push({
      role: 'assistant',
      content: '抱歉，无法开始接龙游戏，请稍后重试。'
    })
    saveMessages(messages.value)
  } finally {
    loading.value = false
    scrollToBottom()
  }
}

const getRandomIdiom = async () => {
  loading.value = true
  scrollToBottom()

  try {
    const response = await api.get('/api/idiom/random')
    const data = response.data

    messages.value.push({
      role: 'assistant',
      content: `📝 随机成语：${data.word}\n\n含义：${data.definition}`
    })
    saveMessages(messages.value)
  } catch (error) {
    messages.value.push({
      role: 'assistant',
      content: '抱歉，无法获取随机成语，请稍后重试。'
    })
    saveMessages(messages.value)
  } finally {
    loading.value = false
    scrollToBottom()
  }
}
</script>

<style scoped>
.ai-chat {
  display: flex;
  flex-direction: column;
  height: calc(100vh - 100px);
  background: rgba(15, 23, 42, 0.6);
  border: 1px solid rgba(244, 114, 192, 0.2);
  border-radius: 12px;
  overflow: hidden;
}

.chat-header {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 16px 20px;
  background: rgba(10, 14, 26, 0.8);
  border-bottom: 1px solid rgba(244, 114, 192, 0.2);
}

.ai-icon {
  width: 40px;
  height: 40px;
}

.header-info h3 {
  margin: 0;
  font-size: 16px;
  font-weight: 600;
  color: #e2e8f0;
  font-family: 'Orbitron', monospace;
  letter-spacing: 1px;
}

.status {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  color: #67c23a;
}

.header-actions {
  display: flex;
  gap: 8px;
  margin-left: auto;
}

.action-btn {
  padding: 8px;
  background: rgba(244, 114, 192, 0.1);
  border: 1px solid rgba(244, 114, 192, 0.3);
  border-radius: 8px;
  color: #f472b6;
  cursor: pointer;
  transition: all 0.2s;
}

.action-btn:hover {
  background: rgba(244, 114, 192, 0.2);
}

.action-btn svg {
  width: 16px;
  height: 16px;
}

.clear-btn {
  padding: 8px;
  background: rgba(245, 108, 108, 0.1);
  border: 1px solid rgba(245, 108, 108, 0.3);
  border-radius: 8px;
  color: #f56c6c;
  cursor: pointer;
  transition: all 0.2s;
}

.clear-btn:hover {
  background: rgba(245, 108, 108, 0.2);
}

.clear-btn svg {
  width: 16px;
  height: 16px;
}

.status-dot {
  width: 8px;
  height: 8px;
  background: #67c23a;
  border-radius: 50%;
  animation: pulse 2s infinite;
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}

.quick-actions {
  display: flex;
  gap: 10px;
  padding: 12px 20px;
  background: rgba(10, 14, 26, 0.5);
  border-bottom: 1px solid rgba(244, 114, 192, 0.1);
  flex-wrap: wrap;
}

.quick-btn {
  padding: 6px 14px;
  background: rgba(244, 114, 192, 0.1);
  border: 1px solid rgba(244, 114, 192, 0.3);
  border-radius: 16px;
  color: #f472b6;
  font-size: 13px;
  cursor: pointer;
  transition: all 0.2s;
}

.quick-btn:hover {
  background: rgba(244, 114, 192, 0.2);
}

.messages-area {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.message-item {
  display: flex;
  gap: 12px;
  max-width: 80%;
}

.message-item.user {
  align-self: flex-end;
  flex-direction: row-reverse;
}

.message-item.assistant {
  align-self: flex-start;
}

.ai-avatar, .user-avatar {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.ai-avatar {
  background: linear-gradient(135deg, rgba(244, 114, 192, 0.2), rgba(124, 58, 237, 0.2));
  border: 1px solid rgba(244, 114, 192, 0.3);
  color: #f472b6;
}

.user-avatar {
  background: linear-gradient(135deg, #f472b6, #7c3aed);
  color: #fff;
}

.ai-avatar svg, .user-avatar svg {
  width: 20px;
  height: 20px;
}

.message-content {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.message-bubble {
  padding: 12px 16px;
  border-radius: 16px;
  line-height: 1.6;
  white-space: pre-wrap;
  word-break: break-word;
  font-size: 14px;
}

.message-item.user .message-bubble {
  background: linear-gradient(135deg, rgba(244, 114, 192, 0.3), rgba(124, 58, 237, 0.3));
  border: 1px solid rgba(244, 114, 192, 0.4);
  color: #e2e8f0;
  border-bottom-right-radius: 4px;
}

.message-item.assistant .message-bubble {
  background: rgba(15, 23, 42, 0.8);
  border: 1px solid rgba(244, 114, 192, 0.2);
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
  background: #f472b6;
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
  border-top: 1px solid rgba(244, 114, 192, 0.2);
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
  background: linear-gradient(135deg, #f472b6, #7c3aed);
  color: #fff;
}

.send-btn:hover:not(:disabled) {
  transform: scale(1.05);
  box-shadow: 0 0 20px rgba(244, 114, 192, 0.4);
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
  border: 1px solid rgba(244, 114, 192, 0.3);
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
  border-color: #f472b6;
}

.message-input:disabled {
  opacity: 0.5;
}

/* Mobile Responsive */
@media (max-width: 768px) {
  .ai-chat {
    height: calc(100vh - 90px);
    border-radius: 8px;
  }

  .chat-header {
    padding: 10px 12px;
    gap: 8px;
  }

  .ai-icon {
    width: 32px;
    height: 32px;
  }

  .header-info h3 {
    font-size: 14px;
  }

  .status {
    font-size: 10px;
  }

  .header-actions {
    gap: 4px;
  }

  .action-btn, .clear-btn {
    padding: 6px;
  }

  .action-btn svg, .clear-btn svg {
    width: 14px;
    height: 14px;
  }

  .quick-actions {
    padding: 8px 12px;
    gap: 6px;
  }

  .quick-btn {
    padding: 4px 10px;
    font-size: 12px;
  }

  .messages-area {
    padding: 12px;
    gap: 12px;
  }

  .message-item {
    max-width: 90%;
    gap: 8px;
  }

  .ai-avatar, .user-avatar {
    width: 28px;
    height: 28px;
  }

  .ai-avatar svg, .user-avatar svg {
    width: 16px;
    height: 16px;
  }

  .message-bubble {
    padding: 8px 12px;
    font-size: 13px;
    border-radius: 12px;
  }

  .message-item.user .message-bubble {
    border-bottom-right-radius: 4px;
  }

  .message-item.assistant .message-bubble {
    border-bottom-left-radius: 4px;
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
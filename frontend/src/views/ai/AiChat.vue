<template>
  <div class="ai-chat">
    <!-- Header -->
    <div class="chat-header">
      <svg class="ai-icon" viewBox="0 0 40 40" fill="none">
        <circle cx="20" cy="20" r="18" stroke="url(#aiGrad)" stroke-width="2"/>
        <path d="M12 15h16M12 20h12M12 25h8" stroke="url(#aiGrad)" stroke-width="2" stroke-linecap="round"/>
        <circle cx="28" cy="25" r="4" fill="#00d4ff" opacity="0.8"/>
        <defs>
          <linearGradient id="aiGrad" x1="0" y1="0" x2="40" y2="40">
            <stop offset="0%" stop-color="#00d4ff"/>
            <stop offset="100%" stop-color="#7c3aed"/>
          </linearGradient>
        </defs>
      </svg>
      <div class="header-info">
        <h3>NEXUS AI</h3>
        <span class="status">
          <span class="status-dot"></span>
          在线
        </span>
      </div>
      <button class="clear-btn" @click="clearHistory" title="清除对话记录">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <polyline points="3,6 5,6 21,6"/>
          <path d="M19 6v14a2 2 0 01-2 2H7a2 2 0 01-2-2V6m3 0V4a2 2 0 012-2h4a2 2 0 012 2v2"/>
        </svg>
      </button>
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
            <circle cx="9" cy="10" r="1.5" fill="currentColor"/>
            <circle cx="15" cy="10" r="1.5" fill="currentColor"/>
            <path d="M9 15c1.5 2 4.5 2 6 0" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
          </svg>
        </div>

        <div class="message-content">
          <div class="message-bubble">
            {{ msg.content }}
          </div>

          <div v-if="msg.images && msg.images.length" class="message-images">
            <el-image
              v-for="(img, idx) in msg.images"
              :key="idx"
              :src="img"
              :preview-src-list="msg.images"
              fit="cover"
              class="chat-image"
            />
          </div>

          <div v-if="msg.intent && msg.intent !== 'error' && msg.intent !== 'unknown'" class="message-tags">
            <span class="intent-tag" :class="msg.intent">{{ intentLabel(msg.intent) }}</span>
            <span v-if="msg.stored" class="stored-tag">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <polyline points="20,6 9,17 4,12"/>
              </svg>
              已存储
            </span>
          </div>

          <div v-if="msg.intent === 'study' && msg.analysis" class="study-analysis">
            <div class="analysis-header">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M12 2L2 7l10 5 10-5-10-5z"/>
              </svg>
              AI 学习分析
            </div>
            <div class="analysis-text">{{ msg.analysis }}</div>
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
            <circle cx="9" cy="10" r="1.5" fill="currentColor"/>
            <circle cx="15" cy="10" r="1.5" fill="currentColor"/>
            <path d="M9 15c1.5 2 4.5 2 6 0" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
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

    <!-- Upload Preview -->
    <div class="upload-area" v-if="uploadFiles.length">
      <div v-for="(file, idx) in uploadFiles" :key="idx" class="upload-preview-item">
        <img v-if="file.type.startsWith('image/')" :src="file.url" />
        <div v-else class="file-preview">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8z"/>
          </svg>
          <span>{{ file.name }}</span>
        </div>
        <span class="remove-upload" @click="removeFile(idx)">×</span>
      </div>
    </div>

    <!-- Input Area -->
    <div class="input-area">
      <input
        type="file"
        ref="fileInputRef"
        @change="handleFileSelect"
        multiple
        accept="image/*,.pdf,.doc,.docx,.txt"
        style="display: none"
      />
      <button class="upload-btn" @click="triggerFileInput" :disabled="loading">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4M17 8l-5-5-5 5M12 3v12"/>
        </svg>
      </button>
      <input
        v-model="inputMessage"
        type="text"
        placeholder="输入消息..."
        class="message-input"
        @keyup.enter="sendMessage"
        :disabled="loading"
      />
      <button class="send-btn" @click="sendMessage" :disabled="loading || (!inputMessage.trim() && !uploadFiles.length)">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <line x1="22" y1="2" x2="11" y2="13"/>
          <polygon points="22,2 15,22 11,13 2,9"/>
        </svg>
      </button>
    </div>
  </div>
</template>

<script setup>
import { ref, nextTick, onMounted, onUnmounted } from 'vue'
import { ElMessage } from 'element-plus'
import api from '../../api/axios'

const messagesRef = ref(null)
const fileInputRef = ref(null)
const inputMessage = ref('')
const loading = ref(false)
const uploadFiles = ref([])

const STORAGE_KEY = 'nexus_ai_messages'

const loadMessages = () => {
  try {
    const saved = localStorage.getItem(STORAGE_KEY)
    if (saved) {
      return JSON.parse(saved)
    }
  } catch (e) {
    console.warn('Failed to load messages from localStorage')
  }
  return [
    {
      role: 'assistant',
      content: '你好！我是 NEXUS AI 助手。\n\n描述你想记录的内容，我会自动整理到对应模块。\n\n支持文字、图片和文件上传。'
    }
  ]
}

const saveMessages = (msgs) => {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(msgs))
  } catch (e) {
    console.warn('Failed to save messages to localStorage')
  }
}

const messages = ref(loadMessages())

const intentLabel = (intent) => {
  const labels = { diet: '饮食', fitness: '健身', finance: '财务', study: '学习' }
  return labels[intent] || intent
}

const clearHistory = () => {
  messages.value = [{
    role: 'assistant',
    content: '你好！我是 NEXUS AI 助手。\n\n描述你想记录的内容，我会自动整理到对应模块。\n\n支持文字、图片和文件上传。'
  }]
  saveMessages(messages.value)
}

const triggerFileInput = () => {
  fileInputRef.value?.click()
}

const handleFileSelect = (e) => {
  const files = Array.from(e.target.files)
  files.forEach(file => {
    const reader = new FileReader()
    reader.onload = (event) => {
      uploadFiles.value.push({
        name: file.name,
        type: file.type,
        url: event.target.result,
        file: file
      })
    }
    reader.readAsDataURL(file)
  })
  e.target.value = ''
}

const removeFile = (idx) => {
  uploadFiles.value.splice(idx, 1)
}

const handlePaste = (e) => {
  const items = e.clipboardData?.items
  if (!items) return
  for (let i = 0; i < items.length; i++) {
    const item = items[i]
    if (item.kind === 'file') {
      const file = item.getAsFile()
      if (file) {
        const reader = new FileReader()
        reader.onload = (event) => {
          uploadFiles.value.push({
            name: file.name || `截图_${Date.now()}.png`,
            type: file.type || 'image/png',
            url: event.target.result,
            file: file
          })
        }
        reader.readAsDataURL(file)
      }
    }
  }
}

const scrollToBottom = () => {
  nextTick(() => {
    if (messagesRef.value) {
      messagesRef.value.scrollTop = messagesRef.value.scrollHeight
    }
  })
}

const sendMessage = async () => {
  if ((!inputMessage.value.trim() && uploadFiles.value.length === 0) || loading.value) return

  const userContent = inputMessage.value.trim()
  const images = uploadFiles.value.filter(f => f.type.startsWith('image/')).map(f => f.url)

  messages.value.push({
    role: 'user',
    content: userContent || '[发送了图片/文件]',
    images: images.length ? images : undefined
  })
  saveMessages(messages.value)

  inputMessage.value = ''
  const currentFiles = [...uploadFiles.value]
  uploadFiles.value = []
  loading.value = true
  scrollToBottom()

  try {
    const formData = new FormData()
    formData.append('message', userContent || '请处理上传的内容')
    currentFiles.forEach(f => {
      formData.append('files', f.file)
    })

    const response = await api.post('/api/ai/chat', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
    const data = response.data

    messages.value.push({
      role: 'assistant',
      content: data.summary || '处理完成',
      intent: data.intent,
      stored: data.stored,
      analysis: data.analysis,
      data: data.data
    })
    saveMessages(messages.value)

    if (data.stored) {
      ElMessage.success({ message: '已存储', offset: 80 })
    } else if (data.intent === 'error' || data.intent === 'unknown') {
      ElMessage.warning({ message: data.summary, offset: 80 })
    }

  } catch (error) {
    messages.value.push({
      role: 'assistant',
      content: '抱歉，发生了错误，请稍后重试。',
      intent: 'error'
    })
    saveMessages(messages.value)
    ElMessage.error({ message: '请求失败', offset: 80 })
  } finally {
    loading.value = false
    scrollToBottom()
  }
}

onMounted(() => {
  document.addEventListener('paste', handlePaste)
})

onUnmounted(() => {
  document.removeEventListener('paste', handlePaste)
})
</script>

<style scoped>
.ai-chat {
  display: flex;
  flex-direction: column;
  height: calc(100vh - 100px);
  background: rgba(15, 23, 42, 0.6);
  border: 1px solid rgba(0, 212, 255, 0.2);
  border-radius: 12px;
  overflow: hidden;
}

.chat-header {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 16px 20px;
  background: rgba(10, 14, 26, 0.8);
  border-bottom: 1px solid rgba(0, 212, 255, 0.2);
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

.clear-btn {
  margin-left: auto;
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
  background: linear-gradient(135deg, rgba(0, 212, 255, 0.2), rgba(124, 58, 237, 0.2));
  border: 1px solid rgba(0, 212, 255, 0.3);
  color: #00d4ff;
}

.user-avatar {
  background: linear-gradient(135deg, #00d4ff, #7c3aed);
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
  background: linear-gradient(135deg, rgba(0, 212, 255, 0.3), rgba(124, 58, 237, 0.3));
  border: 1px solid rgba(0, 212, 255, 0.4);
  color: #e2e8f0;
  border-bottom-right-radius: 4px;
}

.message-item.assistant .message-bubble {
  background: rgba(15, 23, 42, 0.8);
  border: 1px solid rgba(0, 212, 255, 0.2);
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
  background: #00d4ff;
  animation: typing 1.4s infinite;
}

.dot:nth-child(2) { animation-delay: 0.2s; }
.dot:nth-child(3) { animation-delay: 0.4s; }

@keyframes typing {
  0%, 60%, 100% { transform: translateY(0); opacity: 0.5; }
  30% { transform: translateY(-6px); opacity: 1; }
}

.message-images {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.chat-image {
  width: 100px;
  height: 100px;
  border-radius: 8px;
  border: 1px solid rgba(0, 212, 255, 0.3);
  cursor: pointer;
  transition: transform 0.2s;
}

.chat-image:hover {
  transform: scale(1.05);
}

.message-tags {
  display: flex;
  gap: 8px;
  align-items: center;
}

.intent-tag {
  padding: 2px 10px;
  border-radius: 10px;
  font-size: 11px;
  font-weight: 500;
}

.intent-tag.diet { background: rgba(244, 114, 182, 0.2); color: #f472b6; }
.intent-tag.fitness { background: rgba(103, 194, 58, 0.2); color: #67c23a; }
.intent-tag.finance { background: rgba(230, 162, 60, 0.2); color: #e6a23c; }
.intent-tag.study { background: rgba(0, 212, 255, 0.2); color: #00d4ff; }

.stored-tag {
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 2px 8px;
  border-radius: 10px;
  font-size: 11px;
  background: rgba(103, 194, 58, 0.2);
  color: #67c23a;
}

.stored-tag svg {
  width: 12px;
  height: 12px;
}

.study-analysis {
  padding: 12px 14px;
  background: rgba(0, 212, 255, 0.08);
  border: 1px solid rgba(0, 212, 255, 0.3);
  border-radius: 10px;
  margin-top: 4px;
}

.analysis-header {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 12px;
  color: #00d4ff;
  margin-bottom: 8px;
}

.analysis-header svg {
  width: 16px;
  height: 16px;
}

.analysis-text {
  font-size: 13px;
  line-height: 1.7;
  color: #8b9dc3;
  white-space: pre-wrap;
}

.upload-area {
  display: flex;
  gap: 10px;
  padding: 12px 20px;
  background: rgba(10, 14, 26, 0.5);
  border-top: 1px solid rgba(0, 212, 255, 0.1);
  flex-wrap: wrap;
}

.upload-preview-item {
  position: relative;
  width: 60px;
  height: 60px;
  border-radius: 8px;
  overflow: hidden;
  border: 1px solid rgba(0, 212, 255, 0.3);
}

.upload-preview-item img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.file-preview {
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background: rgba(15, 23, 42, 0.8);
  color: #8b9dc3;
  font-size: 8px;
  gap: 4px;
}

.file-preview svg {
  width: 24px;
  height: 24px;
}

.remove-upload {
  position: absolute;
  top: -6px;
  right: -6px;
  width: 18px;
  height: 18px;
  background: #f56c6c;
  border-radius: 50%;
  color: #fff;
  font-size: 14px;
  line-height: 18px;
  text-align: center;
  cursor: pointer;
}

.input-area {
  display: flex;
  gap: 12px;
  padding: 16px 20px;
  background: rgba(10, 14, 26, 0.8);
  border-top: 1px solid rgba(0, 212, 255, 0.2);
  align-items: center;
}

.upload-btn, .send-btn {
  width: 42px;
  height: 42px;
  border-radius: 50%;
  border: none;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.2s;
}

.upload-btn {
  background: rgba(0, 212, 255, 0.1);
  border: 1px solid rgba(0, 212, 255, 0.3);
  color: #00d4ff;
}

.upload-btn:hover:not(:disabled) {
  background: rgba(0, 212, 255, 0.2);
}

.upload-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.upload-btn svg, .send-btn svg {
  width: 20px;
  height: 20px;
}

.send-btn {
  background: linear-gradient(135deg, #00d4ff, #7c3aed);
  color: #fff;
}

.send-btn:hover:not(:disabled) {
  transform: scale(1.05);
  box-shadow: 0 0 20px rgba(0, 212, 255, 0.4);
}

.send-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
  transform: none;
}

.message-input {
  flex: 1;
  height: 42px;
  padding: 0 18px;
  background: rgba(15, 23, 42, 0.8);
  border: 1px solid rgba(0, 212, 255, 0.3);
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
  border-color: #00d4ff;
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

  .clear-btn {
    padding: 6px;
  }

  .clear-btn svg {
    width: 14px;
    height: 14px;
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

  .chat-image {
    width: 70px;
    height: 70px;
  }

  .intent-tag, .stored-tag {
    font-size: 10px;
    padding: 1px 6px;
  }

  .study-analysis {
    padding: 8px 10px;
  }

  .analysis-header {
    font-size: 11px;
  }

  .analysis-text {
    font-size: 12px;
  }

  .upload-area {
    padding: 8px 12px;
    gap: 8px;
  }

  .upload-preview-item {
    width: 48px;
    height: 48px;
  }

  .input-area {
    padding: 10px 12px;
    gap: 8px;
  }

  .upload-btn, .send-btn {
    width: 36px;
    height: 36px;
  }

  .upload-btn svg, .send-btn svg {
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

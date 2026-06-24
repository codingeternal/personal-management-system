<template>
  <div class="mobile-chat">
    <div class="chat-header">
      <svg class="logo-icon" viewBox="0 0 40 40" fill="none">
        <circle cx="20" cy="20" r="18" stroke="url(#logoGrad)" stroke-width="2"/>
        <path d="M12 15h16M12 20h12M12 25h8" stroke="url(#logoGrad)" stroke-width="2" stroke-linecap="round"/>
        <circle cx="28" cy="25" r="4" fill="#00d4ff" opacity="0.8"/>
        <defs>
          <linearGradient id="logoGrad" x1="0" y1="0" x2="40" y2="40">
            <stop offset="0%" stop-color="#00d4ff"/>
            <stop offset="100%" stop-color="#7c3aed"/>
          </linearGradient>
        </defs>
      </svg>
      <div class="header-info">
        <h1>NEXUS AI</h1>
        <span class="status">在线</span>
      </div>
    </div>

    <div class="messages" ref="messagesRef">
      <div
        v-for="(msg, index) in messages"
        :key="index"
        :class="['message', msg.role]"
      >
        <div class="bubble">{{ msg.content }}</div>
        <div v-if="msg.images && msg.images.length" class="bubble-images">
          <img v-for="(img, idx) in msg.images" :key="idx" :src="img" @click="previewImage(img)" />
        </div>
        <div v-if="msg.intent && msg.stored" class="stored-badge">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <polyline points="20,6 9,17 4,12"/>
          </svg>
          已存储
        </div>
        <div v-if="msg.intent === 'study' && msg.analysis" class="analysis-card">
          <div class="analysis-title">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M12 2L2 7l10 5 10-5-10-5z"/>
            </svg>
            AI 学习分析
          </div>
          <div class="analysis-content">{{ msg.analysis }}</div>
        </div>
      </div>

      <div v-if="loading" class="message assistant">
        <div class="bubble loading">
          <span class="dot"></span>
          <span class="dot"></span>
          <span class="dot"></span>
        </div>
      </div>
    </div>

    <div class="upload-preview" v-if="uploadFiles.length">
      <div v-for="(file, idx) in uploadFiles" :key="idx" class="preview-item">
        <img v-if="file.type.startsWith('image/')" :src="file.url" class="preview-img" />
        <div v-else class="preview-file">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8z"/>
          </svg>
          {{ file.name }}
        </div>
        <span class="remove-btn" @click="removeFile(idx)">×</span>
      </div>
    </div>

    <div class="input-area">
      <div class="input-row">
        <label class="upload-btn">
          <input type="file" ref="fileInputRef" @change="handleFileSelect" multiple accept="image/*,.pdf,.doc,.docx,.txt" />
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4M17 8l-5-5-5 5M12 3v12"/>
          </svg>
        </label>
        <input
          v-model="inputMessage"
          type="text"
          placeholder="输入消息..."
          @keyup.enter="sendMessage"
          class="message-input"
        />
        <button @click="sendMessage" :disabled="loading || (!inputMessage.trim() && !uploadFiles.length)" class="send-btn">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <line x1="22" y1="2" x2="11" y2="13"/>
            <polygon points="22,2 15,22 11,13 2,9"/>
          </svg>
        </button>
      </div>
    </div>

    <el-image-viewer v-if="showViewer" :url-list="[previewUrl]" @close="showViewer = false" />
  </div>
</template>

<script setup>
import { ref, nextTick, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import api from '../../api/axios'

const messagesRef = ref(null)
const fileInputRef = ref(null)
const inputMessage = ref('')
const loading = ref(false)
const uploadFiles = ref([])
const showViewer = ref(false)
const previewUrl = ref('')

const messages = ref([
  {
    role: 'assistant',
    content: '你好！我是 NEXUS AI 助手。\n\n在手机上也可以轻松记录，支持发送文字、图片和文件。'
  }
])

const previewImage = (url) => {
  previewUrl.value = url
  showViewer = true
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
            file: dataTransferToFile(file, file.name || `截图_${Date.now()}.png`, file.type || 'image/png')
          })
        }
        reader.readAsDataURL(file)
      }
    }
  }
}

const dataTransferToFile = (data, name, type) => {
  return new File([data], name, { type })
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
  const files = uploadFiles.value.filter(f => !f.type.startsWith('image/'))

  messages.value.push({
    role: 'user',
    content: userContent || (files.length ? `[发送了 ${files.length} 个文件]` : '[发送了图片]'),
    images: images.length ? images : undefined
  })

  inputMessage.value = ''
  const currentFiles = [...uploadFiles.value]
  uploadFiles.value = []
  loading.value = true
  scrollToBottom()

  try {
    const formData = new FormData()
    formData.append('message', userContent || (currentFiles.length ? '请处理上传的文件' : ''))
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

    if (data.stored) {
      ElMessage.success({ message: '已存储', offset: 60 })
    }

  } catch (error) {
    messages.value.push({
      role: 'assistant',
      content: '抱歉发生了错误，请稍后重试。'
    })
    ElMessage.error({ message: '请求失败', offset: 60 })
  } finally {
    loading.value = false
    scrollToBottom()
  }
}

onMounted(() => {
  scrollToBottom()
  document.addEventListener('paste', handlePaste)
})
</script>

<style scoped>
.mobile-chat {
  display: flex;
  flex-direction: column;
  height: 100vh;
  background: #0a0e1a;
  max-width: 100%;
  overflow: hidden;
}

.chat-header {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 16px 20px;
  background: rgba(15, 23, 42, 0.95);
  border-bottom: 1px solid rgba(0, 212, 255, 0.3);
}

.logo-icon {
  width: 40px;
  height: 40px;
}

.header-info h1 {
  font-size: 18px;
  font-weight: 700;
  color: #e2e8f0;
  margin: 0;
  font-family: 'Orbitron', monospace;
  letter-spacing: 2px;
}

.header-info .status {
  font-size: 12px;
  color: #67c23a;
}

.messages {
  flex: 1;
  overflow-y: auto;
  padding: 16px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.message {
  display: flex;
  flex-direction: column;
  max-width: 85%;
}

.message.user {
  align-self: flex-end;
  align-items: flex-end;
}

.message.assistant {
  align-self: flex-start;
  align-items: flex-start;
}

.bubble {
  padding: 12px 16px;
  border-radius: 16px;
  line-height: 1.5;
  white-space: pre-wrap;
  word-break: break-word;
}

.message.user .bubble {
  background: linear-gradient(135deg, rgba(0, 212, 255, 0.3), rgba(124, 58, 237, 0.3));
  border: 1px solid rgba(0, 212, 255, 0.3);
  color: #e2e8f0;
  border-bottom-right-radius: 4px;
}

.message.assistant .bubble {
  background: rgba(15, 23, 42, 0.8);
  border: 1px solid rgba(0, 212, 255, 0.2);
  color: #e2e8f0;
  border-bottom-left-radius: 4px;
}

.bubble-images {
  display: flex;
  gap: 8px;
  margin-top: 8px;
  flex-wrap: wrap;
}

.bubble-images img {
  max-width: 150px;
  max-height: 150px;
  border-radius: 8px;
  cursor: pointer;
  border: 1px solid rgba(0, 212, 255, 0.3);
}

.stored-badge {
  display: flex;
  align-items: center;
  gap: 4px;
  margin-top: 4px;
  font-size: 11px;
  color: #67c23a;
}

.stored-badge svg {
  width: 12px;
  height: 12px;
}

.analysis-card {
  margin-top: 8px;
  padding: 12px;
  background: rgba(0, 212, 255, 0.1);
  border: 1px solid rgba(0, 212, 255, 0.3);
  border-radius: 10px;
}

.analysis-title {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  color: #00d4ff;
  margin-bottom: 8px;
}

.analysis-title svg {
  width: 14px;
  height: 14px;
}

.analysis-content {
  font-size: 13px;
  line-height: 1.6;
  color: #8b9dc3;
  white-space: pre-wrap;
}

.loading {
  display: flex;
  gap: 4px;
  padding: 12px 16px;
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

.upload-preview {
  display: flex;
  gap: 8px;
  padding: 8px 16px;
  overflow-x: auto;
  background: rgba(15, 23, 42, 0.5);
}

.preview-item {
  position: relative;
  width: 60px;
  height: 60px;
  flex-shrink: 0;
  border-radius: 8px;
  overflow: hidden;
  border: 1px solid rgba(0, 212, 255, 0.3);
}

.preview-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.preview-file {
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

.preview-file svg {
  width: 20px;
  height: 20px;
}

.remove-btn {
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
  padding: 12px 16px;
  background: rgba(15, 23, 42, 0.95);
  border-top: 1px solid rgba(0, 212, 255, 0.3);
}

.input-row {
  display: flex;
  gap: 10px;
  align-items: center;
}

.upload-btn {
  width: 40px;
  height: 40px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(0, 212, 255, 0.1);
  border: 1px solid rgba(0, 212, 255, 0.3);
  border-radius: 10px;
  cursor: pointer;
  flex-shrink: 0;
}

.upload-btn svg {
  width: 20px;
  height: 20px;
  color: #00d4ff;
}

.upload-btn input {
  display: none;
}

.message-input {
  flex: 1;
  height: 40px;
  padding: 0 14px;
  background: rgba(15, 23, 42, 0.8);
  border: 1px solid rgba(0, 212, 255, 0.3);
  border-radius: 20px;
  color: #e2e8f0;
  font-size: 14px;
  outline: none;
}

.message-input::placeholder {
  color: #8b9dc3;
}

.message-input:focus {
  border-color: #00d4ff;
}

.send-btn {
  width: 40px;
  height: 40px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #00d4ff, #7c3aed);
  border: none;
  border-radius: 50%;
  cursor: pointer;
  flex-shrink: 0;
}

.send-btn svg {
  width: 18px;
  height: 18px;
  color: #fff;
}

.send-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}
</style>

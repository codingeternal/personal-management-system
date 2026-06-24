<template>
  <div class="app-wrapper">
    <div v-if="networkState.pending" class="network-progress"></div>
    <div class="bg-animation">
      <div class="grid"></div>
      <div class="glow glow-1"></div>
      <div class="glow glow-2"></div>
      <div class="glow glow-3"></div>
    </div>

    <el-container class="app-container">
      <el-aside width="220px" class="sidebar" v-show="!isMobile || mobileNavOpen">
        <div class="sidebar-logo">
          <div class="logo">
            <svg class="logo-icon" viewBox="0 0 40 40" fill="none">
              <circle cx="20" cy="20" r="18" stroke="url(#logoGrad)" stroke-width="2"/>
              <path d="M12 20L18 26L28 14" stroke="url(#logoGrad)" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>
              <defs>
                <linearGradient id="logoGrad" x1="0" y1="0" x2="40" y2="40">
                  <stop offset="0%" stop-color="#00d4ff"/>
                  <stop offset="100%" stop-color="#7c3aed"/>
                </linearGradient>
              </defs>
            </svg>
            <span>NEXUS</span>
          </div>
          <div class="hamburger-close" @click="mobileNavOpen = false" v-if="isMobile">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="20" height="20">
              <line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/>
            </svg>
          </div>
        </div>

        <el-menu
          :default-active="$route.path"
          class="sidebar-menu"
          :background-color="'transparent'"
          text-color="#8b9dc3"
          active-text-color="#00d4ff"
          @select="handleMenuSelect"
        >
          <el-menu-item index="/">
            <svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <rect x="3" y="3" width="7" height="7" rx="1"/>
              <rect x="14" y="3" width="7" height="7" rx="1"/>
              <rect x="3" y="14" width="7" height="7" rx="1"/>
              <rect x="14" y="14" width="7" height="7" rx="1"/>
            </svg>
            <span>首页概览</span>
          </el-menu-item>
          <el-menu-item index="/diet">
            <svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M12 2C8 2 5 5 5 9c0 3 2 5.5 4 7.5V20a2 2 0 002 2h2a2 2 0 002-2v-3.5c2-2 4-4.5 4-7.5 0-4-3-7-7-7z"/>
              <path d="M12 2v4"/>
            </svg>
            <span>饮食管理</span>
          </el-menu-item>
          <el-menu-item index="/fitness">
            <svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M6.5 6.5L17.5 17.5M6.5 17.5L17.5 6.5"/>
              <circle cx="12" cy="12" r="9"/>
            </svg>
            <span>健身管理</span>
          </el-menu-item>
          <el-menu-item index="/finance">
            <svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M12 2v20M17 5H9.5a3.5 3.5 0 000 7h5a3.5 3.5 0 010 7H6"/>
            </svg>
            <span>财务管理</span>
          </el-menu-item>
          <el-menu-item index="/finance-mentor">
            <svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M4 19V5"/>
              <path d="M4 19h16"/>
              <path d="M7 15l3-3 3 2 5-7"/>
              <path d="M16 7h2v2"/>
            </svg>
            <span>财经教练</span>
          </el-menu-item>
          <el-menu-item index="/todo">
            <svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M9 11l3 3L22 4"/>
              <path d="M21 12v7a2 2 0 01-2 2H5a2 2 0 01-2-2V5a2 2 0 012-2h11"/>
            </svg>
            <span>每日待办</span>
          </el-menu-item>
          <el-menu-item index="/study">
            <svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M2 3h6a4 4 0 014 4v14a3 3 0 00-3-3H2z"/>
              <path d="M22 3h-6a4 4 0 00-4 4v14a3 3 0 013-3h7z"/>
            </svg>
            <span>学习管理</span>
          </el-menu-item>
          <el-menu-item index="/investment">
            <svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M12 2L2 7l10 5 10-5-10-5z"/>
              <path d="M2 17l10 5 10-5"/>
              <path d="M2 12l10 5 10-5"/>
            </svg>
            <span>投资管理</span>
          </el-menu-item>
          <el-menu-item index="/ai">
            <svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M12 2a4 4 0 014 4v1h2a2 2 0 012 2v3a2 2 0 01-2 2h-1v1a4 4 0 01-8 0v-1H6a2 2 0 01-2-2v-3a2 2 0 012-2h2V6a4 4 0 014-4z"/>
              <circle cx="9" cy="13" r="1" fill="currentColor"/>
              <circle cx="15" cy="13" r="1" fill="currentColor"/>
              <path d="M9 17h6"/>
            </svg>
            <span>AI 对话</span>
          </el-menu-item>
          <el-menu-item index="/idiom">
            <svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M4 19.5A2.5 2.5 0 016.5 17H20"/>
              <path d="M6.5 2H20v20H6.5A2.5 2.5 0 014 19.5v-15A2.5 2.5 0 016.5 2z"/>
              <path d="M8 7h8M8 11h6"/>
            </svg>
            <span>成语学习</span>
          </el-menu-item>
          <el-menu-item index="/sage">
            <svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <circle cx="12" cy="8" r="5"/>
              <path d="M3 21c0-4 4-8 9-8s9 4 9 8"/>
              <path d="M12 3v2M8 5l1 1M16 5l-1 1"/>
            </svg>
            <span>智者对话</span>
          </el-menu-item>
          <el-menu-item index="/data">
            <svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v6c0 1.7 3.6 3 8 3s8-1.3 8-3V5"/>
              <path d="M4 11v6c0 1.7 3.6 3 8 3s8-1.3 8-3v-6"/>
            </svg>
            <span>数据中心</span>
          </el-menu-item>
        </el-menu>
      </el-aside>

      <el-container>
        <el-header class="header">
          <div class="header-left">
            <div class="hamburger" @click="mobileNavOpen = !mobileNavOpen" v-if="isMobile">
              <span></span>
              <span></span>
              <span></span>
            </div>
            <h2>{{ pageTitle }}</h2>
          </div>
          <div class="header-time">{{ currentTime }}</div>
        </el-header>
        <el-main class="main-content">
          <router-view />
        </el-main>
      </el-container>
    </el-container>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { networkState } from './api/axios'
import { startTodoReminderPolling, stopTodoReminderPolling } from './services/todoReminder'

const route = useRoute()
const router = useRouter()
const currentTime = ref('')
const mobileNavOpen = ref(false)
const isMobile = ref(false)

const handleMenuSelect = (index) => {
  if (isMobile.value) {
    mobileNavOpen.value = false
  }
  router.push(index)
}

const checkMobile = () => {
  isMobile.value = window.innerWidth <= 768
  if (!isMobile.value) {
    mobileNavOpen.value = false
  }
}

const titles = {
  '/': '首页概览',
  '/diet': '饮食管理',
  '/fitness': '健身管理',
  '/finance': '财务管理',
  '/finance-mentor': '财经教练',
  '/todo': '每日待办',
  '/study': '学习管理',
  '/investment': '投资管理',
  '/data': '数据中心',
  '/ai': 'AI 对话',
  '/idiom': '成语学习',
  '/sage': '智者对话'
}

const pageTitle = computed(() => titles[route.path] || '个人管理系统')

const updateTime = () => {
  const now = new Date()
  currentTime.value = now.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit',
    hour12: false
  })
}

let timer
onMounted(() => {
  checkMobile()
  window.addEventListener('resize', checkMobile)
  updateTime()
  timer = setInterval(updateTime, 1000)
  startTodoReminderPolling()
})

onUnmounted(() => {
  window.removeEventListener('resize', checkMobile)
  clearInterval(timer)
  stopTodoReminderPolling()
})
</script>

<style>
:root {
  --bg-dark: #0a0e1a;
  --bg-card: rgba(15, 23, 42, 0.8);
  --bg-sidebar: rgba(10, 14, 26, 0.95);
  --accent-cyan: #00d4ff;
  --accent-purple: #7c3aed;
  --accent-pink: #f472b6;
  --accent-green: #67c23a;
  --accent-orange: #e6a23c;
  --accent-red: #f56c6c;
  --text-primary: #e2e8f0;
  --text-secondary: #8b9dc3;
  --border-glow: rgba(0, 212, 255, 0.3);
  --panel-solid: #0f172a;
  --panel-soft: rgba(15, 23, 42, 0.96);
  --panel-hover: rgba(0, 212, 255, 0.12);
  --el-bg-color: #0f172a;
  --el-bg-color-page: #0a0e1a;
  --el-bg-color-overlay: #111827;
  --el-fill-color: rgba(15, 23, 42, 0.96);
  --el-fill-color-light: rgba(30, 41, 59, 0.96);
  --el-fill-color-lighter: rgba(30, 41, 59, 0.82);
  --el-fill-color-extra-light: rgba(15, 23, 42, 0.72);
  --el-fill-color-blank: rgba(15, 23, 42, 0.96);
  --el-text-color-primary: #e2e8f0;
  --el-text-color-regular: #cbd5e1;
  --el-text-color-secondary: #8b9dc3;
  --el-text-color-placeholder: #64748b;
  --el-border-color: rgba(0, 212, 255, 0.28);
  --el-border-color-light: rgba(0, 212, 255, 0.22);
  --el-border-color-lighter: rgba(0, 212, 255, 0.16);
  --el-border-color-extra-light: rgba(0, 212, 255, 0.12);
  --el-mask-color: rgba(2, 6, 23, 0.68);
  --el-mask-color-extra-light: rgba(2, 6, 23, 0.45);
  --el-disabled-bg-color: rgba(30, 41, 59, 0.5);
  --el-disabled-text-color: #64748b;
}

/* ========== Shared Component Styles ========== */
.page-container {
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.page-card {
  background: var(--bg-card) !important;
  backdrop-filter: blur(20px);
  border: 1px solid var(--border-glow) !important;
  border-radius: 12px !important;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-title {
  display: flex;
  align-items: center;
  gap: 10px;
  color: var(--text-primary);
  font-weight: 600;
}

.header-title svg {
  width: 20px;
  height: 20px;
  color: var(--accent-cyan);
}

.form-label {
  color: var(--text-secondary) !important;
}

.stats-row {
  margin: 0 !important;
}

.stat-box {
  padding: 16px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  gap: 12px;
  border: 1px solid;
}

.stat-icon {
  width: 40px;
  height: 40px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.stat-icon svg {
  width: 20px;
  height: 20px;
}

.stat-info {
  flex: 1;
}

.stat-value {
  font-size: 20px;
  font-weight: 700;
  font-family: 'Orbitron', monospace;
  color: var(--text-primary);
}

.stat-label {
  font-size: 12px;
  color: var(--text-secondary);
  margin-top: 2px;
}

.monospace-value {
  font-family: 'Orbitron', monospace;
  color: var(--text-primary);
}

/* Mobile Responsive */
@media (max-width: 768px) {
  .page-container {
    padding: 8px;
    gap: 12px;
  }

  .page-card :deep(.el-card__body) {
    padding: 8px;
  }

  .stat-box {
    padding: 10px;
    gap: 8px;
  }

  .stat-icon {
    width: 32px;
    height: 32px;
    flex-shrink: 0;
  }

  .stat-icon svg {
    width: 16px;
    height: 16px;
  }

  .stat-value {
    font-size: 15px !important;
  }

  .stat-label {
    font-size: 10px !important;
  }
}

* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

.network-progress {
  position: fixed;
  top: 0;
  left: 0;
  z-index: 3000;
  width: 35%;
  height: 2px;
  background: linear-gradient(90deg, var(--accent-cyan), var(--accent-purple));
  box-shadow: 0 0 10px var(--accent-cyan);
  animation: network-loading 1s ease-in-out infinite;
}

@keyframes network-loading {
  0% { transform: translateX(-100%); }
  100% { transform: translateX(385%); }
}

body {
  font-family: 'Rajdhani', 'Helvetica Neue', Arial, sans-serif;
  background: var(--bg-dark);
  color: var(--text-primary);
}

html,
body,
#app {
  min-height: 100%;
  background: var(--bg-dark) !important;
}

.app-wrapper {
  position: relative;
  min-height: 100vh;
  overflow: hidden;
}

.app-container {
  position: relative;
  z-index: 1;
  height: 100vh;
  display: flex;
}

.main-content {
  flex: 1;
  overflow-y: auto;
  background: transparent;
  padding: 24px;
}

.bg-animation {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  z-index: 0;
  overflow: hidden;
}

.bg-animation .grid {
  position: absolute;
  inset: 0;
  background-image:
    linear-gradient(rgba(0, 212, 255, 0.03) 1px, transparent 1px),
    linear-gradient(90deg, rgba(0, 212, 255, 0.03) 1px, transparent 1px);
  background-size: 50px 50px;
  animation: gridMove 20s linear infinite;
}

@keyframes gridMove {
  0% { transform: perspective(500px) rotateX(60deg) translateY(0); }
  100% { transform: perspective(500px) rotateX(60deg) translateY(50px); }
}

.bg-animation .glow {
  position: absolute;
  border-radius: 50%;
  filter: blur(100px);
  opacity: 0.4;
  animation: float 10s ease-in-out infinite;
}

.glow-1 {
  width: 400px;
  height: 400px;
  background: var(--accent-cyan);
  top: -100px;
  right: -100px;
  animation-delay: 0s;
}

.glow-2 {
  width: 300px;
  height: 300px;
  background: var(--accent-purple);
  bottom: -50px;
  left: 20%;
  animation-delay: -3s;
}

.glow-3 {
  width: 250px;
  height: 250px;
  background: var(--accent-pink);
  top: 40%;
  right: 30%;
  animation-delay: -6s;
}

@keyframes float {
  0%, 100% { transform: translate(0, 0) scale(1); }
  33% { transform: translate(30px, -30px) scale(1.1); }
  66% { transform: translate(-20px, 20px) scale(0.9); }
}

.app-container {
  position: relative;
  z-index: 1;
  height: 100vh;
}

.sidebar {
  background: var(--bg-sidebar);
  border-right: 1px solid var(--border-glow);
  backdrop-filter: blur(20px);
}

.logo {
  height: 70px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
  background: linear-gradient(135deg, rgba(0, 212, 255, 0.1), rgba(124, 58, 237, 0.1));
  border-bottom: 1px solid var(--border-glow);
}

.logo-icon {
  width: 40px;
  height: 40px;
}

.logo span {
  font-family: 'Orbitron', monospace;
  font-size: 22px;
  font-weight: 700;
  background: linear-gradient(135deg, var(--accent-cyan), var(--accent-purple));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  letter-spacing: 3px;
}

.sidebar-menu {
  border: none !important;
  background: transparent !important;
}

.sidebar-menu .el-menu-item {
  height: 55px;
  line-height: 55px;
  margin: 4px 8px;
  border-radius: 8px;
  transition: all 0.3s ease;
}

.sidebar-menu .el-menu-item:hover {
  background: rgba(0, 212, 255, 0.1) !important;
}

.sidebar-menu .el-menu-item.is-active {
  background: linear-gradient(90deg, rgba(0, 212, 255, 0.2), rgba(124, 58, 237, 0.1)) !important;
  border-left: 3px solid var(--accent-cyan);
}

.nav-icon {
  width: 20px;
  height: 20px;
  margin-right: 10px;
}

.header {
  background: var(--bg-card);
  backdrop-filter: blur(20px);
  border-bottom: 1px solid var(--border-glow);
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 30px;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 12px;
}

.hamburger {
  display: none;
  flex-direction: column;
  gap: 5px;
  cursor: pointer;
  padding: 8px;
}

.hamburger span {
  width: 24px;
  height: 2px;
  background: var(--accent-cyan);
  transition: all 0.3s ease;
}

.header h2 {
  font-family: 'Orbitron', monospace;
  font-weight: 500;
  color: var(--text-primary);
  letter-spacing: 2px;
}

.header-time {
  font-family: 'Orbitron', monospace;
  font-size: 14px;
  color: var(--accent-cyan);
  letter-spacing: 1px;
}

.el-card {
  background: var(--bg-card) !important;
  backdrop-filter: blur(20px);
  border: 1px solid var(--border-glow) !important;
  border-radius: 12px !important;
}

.el-table {
  background: transparent !important;
  --el-table-bg-color: transparent;
  --el-table-tr-bg-color: transparent;
  --el-table-header-bg-color: rgba(0, 212, 255, 0.1);
  --el-table-row-hover-bg-color: rgba(0, 212, 255, 0.05);
  --el-table-border-color: var(--border-glow);
  color: var(--text-primary) !important;
}

.el-input__wrapper,
.el-textarea__inner {
  background: rgba(15, 23, 42, 0.8) !important;
  border: 1px solid var(--border-glow) !important;
  box-shadow: none !important;
  color: var(--text-primary) !important;
}

.el-input__inner,
.el-textarea__inner {
  color: var(--text-primary) !important;
}

.el-button--primary {
  background: linear-gradient(135deg, var(--accent-cyan), var(--accent-purple)) !important;
  border: none !important;
  box-shadow: 0 0 20px rgba(0, 212, 255, 0.3);
}

.el-button--primary:hover {
  box-shadow: 0 0 30px rgba(0, 212, 255, 0.5);
}

.el-tag {
  border-radius: 6px;
}

.pager { margin-top: 18px; justify-content: flex-end; }

.el-radio-button__inner {
  background: rgba(15, 23, 42, 0.8) !important;
  border: 1px solid var(--border-glow) !important;
  color: var(--text-secondary) !important;
}

.el-radio-button__orig-radio:checked + .el-radio-button__inner {
  background: linear-gradient(135deg, var(--accent-cyan), var(--accent-purple)) !important;
  border-color: var(--accent-cyan) !important;
  color: var(--text-primary) !important;
}

.el-divider {
  border-color: var(--border-glow) !important;
}

.el-empty__description {
  color: var(--text-secondary) !important;
}

.el-select-dropdown,
.el-popper,
.el-dropdown-menu,
.el-picker-panel,
.el-date-picker {
  background: var(--bg-card) !important;
  border-color: var(--border-glow) !important;
}

.el-select-dropdown__item,
.el-dropdown-menu__item,
.el-picker-panel__body,
.el-date-picker__body {
  color: var(--text-primary) !important;
}

.el-select-dropdown__item:hover,
.el-dropdown-menu__item:hover,
.el-picker-panel__body-item:hover {
  background: rgba(0, 212, 255, 0.1) !important;
}

.el-popper__arrow::before,
.el-popper.is-dark .el-popper__arrow::before {
  background: var(--bg-card) !important;
  border-color: var(--border-glow) !important;
}

.el-input__prefix,
.el-input__suffix {
  color: var(--text-secondary) !important;
}

.el-input__count-inner {
  background: transparent !important;
  color: var(--text-secondary) !important;
}

.el-form-item__label {
  color: var(--text-secondary) !important;
}

.el-form-item__error {
  color: #f56c6c !important;
}

.el-button--text {
  color: var(--accent-cyan) !important;
}

.el-button--text:hover {
  color: var(--accent-purple) !important;
}

.el-message-box {
  background: var(--bg-card) !important;
  border-color: var(--border-glow) !important;
}

.el-message-box__title {
  color: var(--text-primary) !important;
}

.el-message-box__message {
  color: var(--text-secondary) !important;
}

.el-dialog {
  background: var(--bg-card) !important;
  border: 1px solid var(--border-glow) !important;
}

.el-dialog__title {
  color: var(--text-primary) !important;
}

.el-notification {
  background: var(--bg-card) !important;
  border-color: var(--border-glow) !important;
}

.el-notification__title,
.el-notification__content {
  color: var(--text-primary) !important;
}

/* Dark theme safety net: prevent Element Plus overlays/panels from falling back to white. */
.el-card,
.el-card__body,
.el-card__header,
.el-form,
.el-table,
.el-table__inner-wrapper,
.el-table__header-wrapper,
.el-table__body-wrapper,
.el-table__empty-block,
.el-table tr,
.el-table th.el-table__cell,
.el-table td.el-table__cell,
.el-pagination,
.el-dialog,
.el-dialog__header,
.el-dialog__body,
.el-dialog__footer,
.el-message-box,
.el-message-box__header,
.el-message-box__content,
.el-message-box__btns,
.el-popover.el-popper,
.el-tooltip__popper,
.el-dropdown__popper,
.el-select__popper,
.el-cascader__dropdown,
.el-picker__popper,
.el-picker-panel,
.el-picker-panel__body-wrapper,
.el-picker-panel__body,
.el-picker-panel__content,
.el-picker-panel__footer,
.el-date-picker,
.el-date-picker__header,
.el-date-picker__time-header,
.el-date-range-picker,
.el-time-panel,
.el-time-panel__content,
.el-time-panel__footer,
.el-time-spinner,
.el-time-spinner__wrapper,
.el-scrollbar,
.el-scrollbar__view,
.el-empty,
.el-loading-mask,
.el-overlay {
  background: var(--panel-soft) !important;
  color: var(--text-primary) !important;
  border-color: var(--border-glow) !important;
}

.el-main,
.el-container,
.el-aside,
.el-header,
.el-footer {
  background: transparent !important;
}

.el-popper,
.el-popper.is-light,
.el-popper.is-dark {
  background: var(--panel-solid) !important;
  color: var(--text-primary) !important;
  border: 1px solid var(--border-glow) !important;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.38), 0 0 24px rgba(0, 212, 255, 0.08) !important;
}

.el-popper.is-light .el-popper__arrow::before,
.el-popper.is-dark .el-popper__arrow::before {
  background: var(--panel-solid) !important;
  border-color: var(--border-glow) !important;
}

.el-select-dropdown__wrap,
.el-select-dropdown__list,
.el-dropdown-menu,
.el-picker-panel__sidebar,
.el-picker-panel__shortcut,
.el-month-table td .cell,
.el-year-table td .cell,
.el-date-table th,
.el-date-table td,
.el-time-spinner__item,
.el-pagination button,
.el-pagination .el-pager li,
.el-pagination .btn-prev,
.el-pagination .btn-next {
  background: transparent !important;
  color: var(--text-primary) !important;
}

.el-input__wrapper,
.el-select__wrapper,
.el-textarea__inner,
.el-input-number,
.el-input-number__decrease,
.el-input-number__increase,
.el-checkbox__inner,
.el-radio__inner {
  background: rgba(15, 23, 42, 0.9) !important;
  border-color: var(--border-glow) !important;
  color: var(--text-primary) !important;
}

.el-select-dropdown__item,
.el-dropdown-menu__item,
.el-cascader-node,
.el-time-spinner__item {
  color: var(--text-primary) !important;
}

.el-select-dropdown__item.hover,
.el-select-dropdown__item:hover,
.el-dropdown-menu__item:not(.is-disabled):focus,
.el-dropdown-menu__item:not(.is-disabled):hover,
.el-cascader-node:not(.is-disabled):focus,
.el-cascader-node:not(.is-disabled):hover,
.el-date-table td.available:hover,
.el-month-table td:not(.disabled) .cell:hover,
.el-year-table td:not(.disabled) .cell:hover,
.el-time-spinner__item:hover,
.el-pagination button:hover,
.el-pagination .el-pager li:hover {
  background: var(--panel-hover) !important;
  color: var(--accent-cyan) !important;
}

.el-select-dropdown__item.selected,
.el-date-table td.current:not(.disabled) .el-date-table-cell__text,
.el-month-table td.current:not(.disabled) .cell,
.el-year-table td.current:not(.disabled) .cell,
.el-pagination .el-pager li.is-active {
  background: linear-gradient(135deg, var(--accent-cyan), var(--accent-purple)) !important;
  color: #e2e8f0 !important;
}

.el-picker-panel__icon-btn,
.el-date-picker__header-label,
.el-date-table-cell,
.el-month-table,
.el-year-table,
.el-time-panel__btn,
.el-pagination__total,
.el-pagination__jump,
.el-pagination__goto,
.el-pagination__classifier {
  color: var(--text-primary) !important;
}

.el-table::before,
.el-table__inner-wrapper::before,
.el-table__border-left-patch {
  background-color: var(--border-glow) !important;
}

.el-table__empty-text,
.el-empty__description p,
.el-dialog__title,
.el-message-box__title,
.el-form-item__label,
.el-checkbox,
.el-radio {
  color: var(--text-primary) !important;
}

.el-button:not(.el-button--primary):not(.el-button--success):not(.el-button--warning):not(.el-button--danger):not(.is-link):not(.el-button--text) {
  background: rgba(15, 23, 42, 0.88) !important;
  border-color: var(--border-glow) !important;
  color: var(--text-primary) !important;
}

/* Mobile Responsive Styles */
@media (max-width: 768px) {
  .app-container {
    flex-direction: column !important;
    height: auto !important;
    min-height: 100vh;
  }

  .sidebar {
    width: 100% !important;
    height: auto !important;
    position: fixed;
    top: 44px;
    left: 0;
    right: 0;
    z-index: 1001;
    display: none;
  }

  .sidebar.is-open,
  .sidebar:not([style*="display: none"]) {
    display: block;
  }

  .sidebar-logo {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 6px 12px;
    height: 44px;
  }

  .logo-icon {
    width: 28px !important;
    height: 28px !important;
  }

  .logo span {
    font-size: 16px !important;
    letter-spacing: 2px;
  }

  .sidebar-menu {
    display: flex;
    flex-wrap: wrap;
    padding: 4px;
  }

  .sidebar-menu .el-menu-item {
    height: 38px;
    line-height: 38px;
    margin: 1px;
    padding: 0 8px !important;
    font-size: 11px;
  }

  .sidebar-menu .el-menu-item span {
    display: inline;
  }

  .sidebar-menu .nav-icon {
    width: 14px;
    height: 14px;
    margin-right: 2px;
  }

  .header {
    padding: 0 12px !important;
    height: 44px !important;
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    z-index: 999;
  }

  .header h2 {
    font-size: 12px !important;
    letter-spacing: 1px;
  }

  .header-time {
    font-size: 10px !important;
  }

  .main-content {
    padding: 8px !important;
    margin-top: 44px;
  }

  .hamburger {
    display: flex;
    padding: 4px;
  }

  .hamburger span {
    width: 18px;
    height: 2px;
  }

  .hamburger-close {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 28px;
    height: 28px;
  }
}
</style>

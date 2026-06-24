<template>
  <div class="calendar-view">
    <!-- 顶部导航 -->
    <div class="calendar-header">
      <button class="back-btn" @click="$router.push('/idiom')">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <line x1="19" y1="12" x2="5" y2="12"/>
          <polyline points="12,19 5,12 12,5"/>
        </svg>
        返回
      </button>
      <h2>学习日历</h2>
      <div class="streak-badge">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <path d="M12 2v4M12 18v4M4.93 4.93l2.83 2.83M16.24 16.24l2.83 2.83M2 12h4M18 12h4"/>
        </svg>
        {{ streak }}天连续
      </div>
    </div>

    <!-- 月份导航 -->
    <div class="month-nav">
      <button class="nav-btn" @click="prevMonth">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <polyline points="15,18 9,12 15,6"/>
        </svg>
      </button>
      <div class="current-month">{{ year }}年{{ month }}月</div>
      <button class="nav-btn" @click="nextMonth">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <polyline points="9,18 15,12 9,6"/>
        </svg>
      </button>
    </div>

    <!-- 日历主体 -->
    <div class="calendar-container">
      <div class="weekdays">
        <div class="weekday" v-for="d in ['一','二','三','四','五','六','日']" :key="d">{{ d }}</div>
      </div>
      <div class="calendar-grid">
        <div
          v-for="(day, idx) in days"
          :key="idx"
          :class="['calendar-day', day.status]"
        >
          <template v-if="day.day > 0">
            <span class="day-number">{{ day.day }}</span>
            <span v-if="day.status === 'checked-in'" class="check-mark">✓</span>
            <button
              v-else-if="day.status === 'today'"
              class="checkin-btn"
              @click="doCheckin"
              :disabled="checked"
            >
              {{ checked ? '已签到' : '签到' }}
            </button>
          </template>
        </div>
      </div>
    </div>

    <!-- 统计信息 -->
    <div class="stats-panel">
      <div class="stat-item">
        <span class="stat-value">{{ checkedCount }}</span>
        <span class="stat-label">本月学习</span>
      </div>
      <div class="stat-item">
        <span class="stat-value">{{ totalLearned }}</span>
        <span class="stat-label">已学成语</span>
      </div>
      <div class="stat-item">
        <span class="stat-value">{{ streak }}</span>
        <span class="stat-label">连续天数</span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import api from '../../api/axios'

const year = ref(new Date().getFullYear())
const month = ref(new Date().getMonth() + 1)
const days = ref([])
const checkedCount = ref(0)
const streak = ref(0)
const totalLearned = ref(0)
const checked = ref(false)

const loadCalendar = async () => {
  try {
    const response = await api.get(`/api/idiom/calendar/${year.value}/${month.value}`)
    const data = response.data
    days.value = data.days || []
    checkedCount.value = data.checked_count || 0
    streak.value = data.streak || 0
    totalLearned.value = data.total_learned || 0

    // 检查今天是否已签到
    const today = new Date().toISOString().split('T')[0]
    checked.value = days.value.some(d =>
      d.status === 'checked-in' &&
      days.value.indexOf(d) === days.value.findIndex(day => day.day === new Date().getDate() && day.status === 'checked-in')
    )
    // 简化：当天是 checked-in 即算已签到
    const todayInMonth = days.value.find(d => d.day === new Date().getDate() && d.status !== 'empty')
    if (todayInMonth) {
      checked.value = todayInMonth.status === 'checked-in'
    }
  } catch (error) {
    ElMessage.error('获取日历失败')
  }
}

const prevMonth = () => {
  if (month.value === 1) {
    year.value--
    month.value = 12
  } else {
    month.value--
  }
  loadCalendar()
}

const nextMonth = () => {
  if (month.value === 12) {
    year.value++
    month.value = 1
  } else {
    month.value++
  }
  loadCalendar()
}

const doCheckin = async () => {
  try {
    await api.post('/api/idiom/quiz/checkin')
    checked.value = true
    ElMessage.success('签到成功！')
    loadCalendar()
  } catch (error) {
    ElMessage.error('签到失败')
  }
}

onMounted(loadCalendar)
</script>

<style scoped>
.calendar-view {
  display: flex;
  flex-direction: column;
  height: calc(100vh - 100px);
  background: rgba(15, 23, 42, 0.6);
  border: 1px solid rgba(244, 114, 192, 0.2);
  border-radius: 12px;
  overflow: hidden;
}

.calendar-header {
  display: flex;
  align-items: center;
  padding: 16px 20px;
  background: rgba(10, 14, 26, 0.8);
  border-bottom: 1px solid rgba(244, 114, 192, 0.2);
  gap: 12px;
}

.calendar-header h2 {
  flex: 1;
  text-align: center;
  font-size: 16px;
  font-weight: 600;
  color: #e2e8f0;
  font-family: 'Orbitron', monospace;
  letter-spacing: 2px;
  margin: 0;
}

.streak-badge {
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 4px 10px;
  background: rgba(244, 114, 192, 0.2);
  border-radius: 12px;
  font-size: 12px;
  color: #f472b6;
}

.streak-badge svg {
  width: 14px;
  height: 14px;
}

.back-btn {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 8px 12px;
  background: rgba(244, 114, 192, 0.1);
  border: 1px solid rgba(244, 114, 192, 0.3);
  border-radius: 8px;
  color: #f472b6;
  font-size: 13px;
  cursor: pointer;
  transition: all 0.2s;
}

.back-btn:hover {
  background: rgba(244, 114, 192, 0.2);
}

.back-btn svg {
  width: 16px;
  height: 16px;
}

.month-nav {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 20px;
  background: rgba(10, 14, 26, 0.5);
  border-bottom: 1px solid rgba(244, 114, 192, 0.1);
}

.current-month {
  font-size: 16px;
  font-weight: 600;
  color: #e2e8f0;
}

.nav-btn {
  padding: 8px 12px;
  background: rgba(244, 114, 192, 0.1);
  border: 1px solid rgba(244, 114, 192, 0.3);
  border-radius: 8px;
  color: #f472b6;
  cursor: pointer;
  transition: all 0.2s;
}

.nav-btn:hover {
  background: rgba(244, 114, 192, 0.2);
}

.nav-btn svg {
  width: 16px;
  height: 16px;
}

.calendar-container {
  flex: 1;
  overflow-y: auto;
  padding: 16px 20px;
}

.weekdays {
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  margin-bottom: 8px;
}

.weekday {
  text-align: center;
  font-size: 12px;
  color: #8b9dc3;
  padding: 8px 0;
}

.calendar-grid {
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  gap: 4px;
}

.calendar-day {
  aspect-ratio: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  border-radius: 10px;
  font-size: 14px;
  background: rgba(15, 23, 42, 0.5);
  position: relative;
}

.calendar-day.empty {
  background: transparent;
}

.calendar-day.future {
  color: #4a5568;
}

.calendar-day.today {
  background: rgba(244, 114, 192, 0.15);
  border: 2px solid rgba(244, 114, 192, 0.4);
}

.calendar-day.checked-in {
  background: rgba(103, 194, 58, 0.2);
  color: #67c23a;
}

.calendar-day.missed {
  background: rgba(245, 108, 108, 0.1);
  color: #f56c6c;
}

.day-number {
  font-weight: 600;
}

.check-mark {
  font-size: 12px;
  font-weight: bold;
  margin-top: 2px;
}

.checkin-btn {
  margin-top: 2px;
  padding: 2px 8px;
  background: linear-gradient(135deg, #f472b6, #7c3aed);
  border: none;
  border-radius: 8px;
  color: #fff;
  font-size: 10px;
  cursor: pointer;
}

.checkin-btn:disabled {
  background: #4a5568;
  cursor: not-allowed;
}

.stats-panel {
  display: flex;
  gap: 12px;
  padding: 16px 20px;
  background: rgba(10, 14, 26, 0.8);
  border-top: 1px solid rgba(244, 114, 192, 0.2);
}

.stat-item {
  flex: 1;
  text-align: center;
  padding: 12px;
  background: rgba(244, 114, 192, 0.1);
  border-radius: 10px;
}

.stat-value {
  display: block;
  font-size: 22px;
  font-weight: 700;
  font-family: 'Orbitron', monospace;
  color: #f472b6;
}

.stat-label {
  font-size: 11px;
  color: #8b9dc3;
  margin-top: 4px;
}

/* Mobile */
@media (max-width: 768px) {
  .calendar-view {
    height: calc(100vh - 90px);
    border-radius: 8px;
  }

  .calendar-header {
    padding: 10px 12px;
  }

  .calendar-header h2 {
    font-size: 14px;
  }

  .calendar-container {
    padding: 10px 12px;
  }

  .weekday {
    font-size: 10px;
    padding: 4px 0;
  }

  .calendar-grid {
    gap: 2px;
  }

  .calendar-day {
    font-size: 12px;
    border-radius: 6px;
  }

  .checkin-btn {
    padding: 1px 4px;
    font-size: 8px;
  }

  .stats-panel {
    padding: 10px 12px;
    gap: 8px;
  }

  .stat-item {
    padding: 8px 4px;
  }

  .stat-value {
    font-size: 18px;
  }

  .stat-label {
    font-size: 9px;
  }
}
</style>
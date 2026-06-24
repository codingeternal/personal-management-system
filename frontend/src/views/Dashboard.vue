<template>
  <div class="dashboard">
    <div class="stats-grid">
      <div class="stat-card diet" @click="$router.push('/diet')">
        <div class="stat-glow"></div>
        <div class="stat-icon">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M12 2C8 2 5 5 5 9c0 3 2 5.5 4 7.5V20a2 2 0 002 2h2a2 2 0 002-2v-3.5c2-2 4-4.5 4-7.5 0-4-3-7-7-7z"/>
            <path d="M12 2v4"/>
          </svg>
        </div>
        <div class="stat-info">
          <div class="stat-value">{{ todayCalories }}</div>
          <div class="stat-label">今日摄入 (千卡)</div>
        </div>
        <div class="stat-arrow">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <polyline points="9,18 15,12 9,6"/>
          </svg>
        </div>
      </div>

      <div class="stat-card fitness" @click="$router.push('/fitness')">
        <div class="stat-glow"></div>
        <div class="stat-icon">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M6.5 6.5L17.5 17.5M6.5 17.5L17.5 6.5M12 12m-9 0a9 9 0 1018 0 9 9 0 10-18 0"/>
          </svg>
        </div>
        <div class="stat-info">
          <div class="stat-value">{{ totalWorkouts }}</div>
          <div class="stat-label">健身记录 (次)</div>
        </div>
        <div class="stat-arrow">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <polyline points="9,18 15,12 9,6"/>
          </svg>
        </div>
      </div>

      <div class="stat-card finance" @click="$router.push('/finance')">
        <div class="stat-glow"></div>
        <div class="stat-icon">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M12 2v20M17 5H9.5a3.5 3.5 0 000 7h5a3.5 3.5 0 010 7H6"/>
          </svg>
        </div>
        <div class="stat-info">
          <div class="stat-value">{{ monthBalance }}</div>
          <div class="stat-label">本月结余 (元)</div>
        </div>
        <div class="stat-arrow">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <polyline points="9,18 15,12 9,6"/>
          </svg>
        </div>
      </div>

      <div class="stat-card study" @click="$router.push('/study')">
        <div class="stat-glow"></div>
        <div class="stat-icon">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M2 3h6a4 4 0 014 4v14a3 3 0 00-3-3H2z"/>
            <path d="M22 3h-6a4 4 0 00-4 4v14a3 3 0 013-3h7z"/>
          </svg>
        </div>
        <div class="stat-info">
          <div class="stat-value">{{ totalStudyHours }}</div>
          <div class="stat-label">学习时长 (小时)</div>
        </div>
        <div class="stat-arrow">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <polyline points="9,18 15,12 9,6"/>
          </svg>
        </div>
      </div>
    </div>

    <div class="charts-grid">
      <el-card class="chart-card">
        <template #header>
          <div class="card-header">
            <div class="header-title">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M12 2L2 7l10 5 10-5-10-5zM2 17l10 5 10-5M2 12l10 5 10-5"/>
              </svg>
              <span>本周饮食摄入</span>
            </div>
          </div>
        </template>
        <div ref="dietChartRef" class="chart-container"></div>
      </el-card>

      <el-card class="chart-card">
        <template #header>
          <div class="card-header">
            <div class="header-title">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <circle cx="12" cy="12" r="10"/>
                <path d="M12 6v6l4 2"/>
              </svg>
              <span>本月财务收支</span>
            </div>
          </div>
        </template>
        <div ref="financeChartRef" class="chart-container"></div>
      </el-card>
    </div>

    <el-card class="recent-card">
      <template #header>
        <div class="header-title">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <circle cx="12" cy="12" r="10"/>
            <polyline points="12,6 12,12 16,14"/>
          </svg>
          <span>最近活动</span>
        </div>
      </template>
      <div class="activity-list">
        <div v-for="item in recentActivities" :key="item.id" class="activity-item">
          <div class="activity-icon" :class="item.type">
            <svg v-if="item.type === 'diet'" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M12 2C8 2 5 5 5 9c0 3 2 5.5 4 7.5V20a2 2 0 002 2h2a2 2 0 002-2v-3.5c2-2 4-4.5 4-7.5 0-4-3-7-7-7z"/>
            </svg>
            <svg v-else-if="item.type === 'fitness'" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M6.5 6.5L17.5 17.5M6.5 17.5L17.5 6.5"/>
            </svg>
            <svg v-else-if="item.type === 'finance'" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M12 2v20M17 5H9.5a3.5 3.5 0 000 7h5a3.5 3.5 0 010 7H6"/>
            </svg>
            <svg v-else viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M2 3h6a4 4 0 014 4v14a3 3 0 00-3-3H2z"/>
            </svg>
          </div>
          <div class="activity-info">
            <div class="activity-title">{{ item.title }}</div>
            <div class="activity-time">{{ item.date }}</div>
          </div>
          <div class="activity-badge" :class="item.type">
            {{ item.type === 'study' ? item.hours + 'h' : item.value }}
          </div>
        </div>
        <el-empty v-if="!recentActivities.length" description="暂无最近活动" />
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import api from '../api/axios'

let echarts = null

const todayCalories = ref(0)
const totalWorkouts = ref(0)
const monthBalance = ref(0)
const totalStudyHours = ref(0)
const recentActivities = ref([])

const dietChartRef = ref(null)
const financeChartRef = ref(null)
let dietChart = null
let financeChart = null
let disposed = false

const loadCharts = async (weeklyDiet, monthlyFinance) => {
  const { default: core } = await import('../charts/dashboardCharts')
  if (disposed) return
  echarts = core
  initCharts(weeklyDiet, monthlyFinance)
}

const scheduleCharts = (weeklyDiet, monthlyFinance) => {
  const run = () => loadCharts(weeklyDiet, monthlyFinance)
  if ('requestIdleCallback' in window) window.requestIdleCallback(run, { timeout: 1200 })
  else window.setTimeout(run, 100)
}

const fetchDashboardData = async () => {
  try {
    const { data } = await api.get('/api/dashboard')
    todayCalories.value = data.stats.today_calories
    totalWorkouts.value = data.stats.total_workouts
    monthBalance.value = data.stats.month_balance
    totalStudyHours.value = data.stats.total_study_hours
    recentActivities.value = data.recent_activities
    scheduleCharts(data.weekly_diet, data.monthly_finance)
  } catch (error) {
    console.error('Failed to fetch dashboard data:', error)
  }
}

const buildRecentActivities = (dietRecords, fitnessRecords, financeRecords, studyRecords) => {
  const activities = []

  dietRecords.slice(-3).forEach(r => {
    activities.push({
      id: `diet-${r.id}`,
      type: 'diet',
      title: r.food_name,
      date: r.date,
      value: r.calories + '卡'
    })
  })

  fitnessRecords.slice(-2).forEach(r => {
    activities.push({
      id: `fitness-${r.id}`,
      type: 'fitness',
      title: r.notes || '运动训练',
      date: r.date,
      value: r.duration + '分钟'
    })
  })

  financeRecords.slice(-3).forEach(r => {
    activities.push({
      id: `finance-${r.id}`,
      type: 'finance',
      title: (r.type === 'income' ? '收入' : '支出') + ' - ' + r.category,
      date: r.date,
      value: r.amount + '元'
    })
  })

  studyRecords.slice(-2).forEach(r => {
    activities.push({
      id: `study-${r.id}`,
      type: 'study',
      title: r.content || '学习记录',
      date: r.date,
      hours: r.hours
    })
  })

  activities.sort((a, b) => new Date(b.date) - new Date(a.date))
  recentActivities.value = activities.slice(0, 6)
}

const initCharts = (weeklyDiet, monthlyFinance) => {
  if (dietChartRef.value) {
    dietChart = echarts.init(dietChartRef.value)
    const last7Days = weeklyDiet.map(item => item.date.substring(5))
    const caloriesData = weeklyDiet.map(item => item.calories)

    dietChart.setOption({
      backgroundColor: 'transparent',
      tooltip: {
        trigger: 'axis',
        backgroundColor: 'rgba(15, 23, 42, 0.9)',
        borderColor: '#00d4ff',
        textStyle: { color: '#e2e8f0' }
      },
      grid: { left: '3%', right: '4%', bottom: '3%', top: '10%', containLabel: true },
      xAxis: {
        type: 'category',
        data: last7Days,
        axisLine: { lineStyle: { color: 'rgba(0, 212, 255, 0.3)' } },
        axisLabel: { color: '#8b9dc3' }
      },
      yAxis: {
        type: 'value',
        name: '千卡',
        axisLine: { lineStyle: { color: 'rgba(0, 212, 255, 0.3)' } },
        axisLabel: { color: '#8b9dc3' },
        splitLine: { lineStyle: { color: 'rgba(0, 212, 255, 0.1)' } }
      },
      series: [{
        data: caloriesData,
        type: 'bar',
        itemStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: '#00d4ff' },
            { offset: 1, color: '#7c3aed' }
          ]),
          borderRadius: [4, 4, 0, 0]
        },
        barWidth: '50%'
      }]
    })
  }

  if (financeChartRef.value) {
    financeChart = echarts.init(financeChartRef.value)
    const { income, expense } = monthlyFinance

    financeChart.setOption({
      backgroundColor: 'transparent',
      tooltip: {
        trigger: 'item',
        backgroundColor: 'rgba(15, 23, 42, 0.9)',
        borderColor: '#00d4ff',
        textStyle: { color: '#e2e8f0' }
      },
      series: [{
        type: 'pie',
        radius: ['40%', '70%'],
        avoidLabelOverlap: false,
        itemStyle: {
          borderRadius: 8,
          borderColor: '#0a0e1a',
          borderWidth: 2
        },
        label: { color: '#8b9dc3' },
        data: [
          { value: income, name: '收入', itemStyle: { color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [{ offset: 0, color: '#67c23a' }, { offset: 1, color: '#85ce61' }]) } },
          { value: expense, name: '支出', itemStyle: { color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [{ offset: 0, color: '#f56c6c' }, { offset: 1, color: '#f78989' }]) } }
        ]
      }]
    })
  }
}

const handleResize = () => {
  dietChart?.resize()
  financeChart?.resize()
}

onMounted(() => {
  fetchDashboardData()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  disposed = true
  window.removeEventListener('resize', handleResize)
  dietChart?.dispose()
  financeChart?.dispose()
})
</script>

<style scoped>
.dashboard {
  padding: 20px;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
  margin-bottom: 24px;
}

.stat-card {
  position: relative;
  padding: 24px;
  background: var(--bg-card);
  border: 1px solid var(--border-glow);
  border-radius: 16px;
  cursor: pointer;
  overflow: hidden;
  transition: all 0.3s ease;
  display: flex;
  align-items: center;
  gap: 16px;
}

.stat-card:hover {
  transform: translateY(-4px);
  border-color: var(--accent-cyan);
  box-shadow: 0 8px 32px rgba(0, 212, 255, 0.2);
}

.stat-glow {
  position: absolute;
  top: -50%;
  left: -50%;
  width: 200%;
  height: 200%;
  opacity: 0.1;
  pointer-events: none;
}

.stat-card.diet .stat-glow { background: radial-gradient(circle, var(--accent-pink), transparent 70%); }
.stat-card.fitness .stat-glow { background: radial-gradient(circle, var(--accent-green), transparent 70%); }
.stat-card.finance .stat-glow { background: radial-gradient(circle, var(--accent-orange), transparent 70%); }
.stat-card.study .stat-glow { background: radial-gradient(circle, var(--accent-cyan), transparent 70%); }

.stat-icon {
  width: 56px;
  height: 56px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.stat-icon svg {
  width: 28px;
  height: 28px;
}

.stat-card.diet .stat-icon { background: rgba(244, 114, 182, 0.2); color: var(--accent-pink); }
.stat-card.fitness .stat-icon { background: rgba(103, 194, 58, 0.2); color: var(--accent-green); }
.stat-card.finance .stat-icon { background: rgba(230, 162, 60, 0.2); color: var(--accent-orange); }
.stat-card.study .stat-icon { background: rgba(0, 212, 255, 0.2); color: var(--accent-cyan); }

.stat-info {
  flex: 1;
}

.stat-value {
  font-size: 28px;
  font-weight: 700;
  color: var(--text-primary);
  font-family: 'Orbitron', monospace;
}

.stat-label {
  font-size: 13px;
  color: var(--text-secondary);
  margin-top: 4px;
}

.stat-arrow {
  width: 24px;
  height: 24px;
  color: var(--text-secondary);
  transition: transform 0.3s ease;
}

.stat-card:hover .stat-arrow {
  transform: translateX(4px);
  color: var(--accent-cyan);
}

.charts-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
  margin-bottom: 24px;
}

.chart-card {
  background: var(--bg-card) !important;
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

.chart-container {
  height: 260px;
}

.recent-card {
  background: var(--bg-card) !important;
}

.activity-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.activity-item {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 14px;
  background: rgba(15, 23, 42, 0.6);
  border: 1px solid rgba(0, 212, 255, 0.15);
  border-radius: 10px;
  transition: all 0.2s ease;
}

.activity-item:hover {
  border-color: rgba(0, 212, 255, 0.4);
  background: rgba(0, 212, 255, 0.05);
}

.activity-icon {
  width: 42px;
  height: 42px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.activity-icon svg {
  width: 20px;
  height: 20px;
}

.activity-icon.diet { background: rgba(244, 114, 182, 0.2); color: var(--accent-pink); }
.activity-icon.fitness { background: rgba(103, 194, 58, 0.2); color: var(--accent-green); }
.activity-icon.finance { background: rgba(230, 162, 60, 0.2); color: var(--accent-orange); }
.activity-icon.study { background: rgba(0, 212, 255, 0.2); color: var(--accent-cyan); }

.activity-info {
  flex: 1;
}

.activity-title {
  color: var(--text-primary);
  font-weight: 500;
  font-size: 14px;
}

.activity-time {
  color: var(--text-secondary);
  font-size: 12px;
  margin-top: 2px;
}

.activity-badge {
  padding: 4px 12px;
  border-radius: 6px;
  font-size: 12px;
  font-weight: 600;
  font-family: 'Orbitron', monospace;
}

.activity-badge.diet { background: rgba(244, 114, 182, 0.2); color: var(--accent-pink); }
.activity-badge.fitness { background: rgba(103, 194, 58, 0.2); color: var(--accent-green); }
.activity-badge.finance { background: rgba(230, 162, 60, 0.2); color: var(--accent-orange); }
.activity-badge.study { background: rgba(0, 212, 255, 0.2); color: var(--accent-cyan); }

/* Mobile Responsive */
@media (max-width: 768px) {
  .dashboard {
    padding: 8px;
  }

  .stats-grid {
    grid-template-columns: repeat(2, 1fr);
    gap: 8px;
    margin-bottom: 12px;
  }

  .stat-card {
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

  .stat-info {
    min-width: 0;
  }

  .stat-value {
    font-size: 14px !important;
    white-space: nowrap;
  }

  .stat-label {
    font-size: 10px !important;
    white-space: nowrap;
  }

  .stat-arrow {
    display: none;
  }

  .charts-grid {
    grid-template-columns: 1fr;
    gap: 8px;
    margin-bottom: 12px;
  }

  .chart-card :deep(.el-card__body) {
    padding: 8px;
  }

  .chart-container {
    height: 140px;
  }

  .chart-container :deep(canvas) {
    max-width: 100%;
    height: 120px !important;
  }

  .recent-card :deep(.el-card__body) {
    padding: 8px;
  }

  .activity-item {
    padding: 6px 0;
  }

  .activity-icon {
    width: 28px;
    height: 28px;
  }

  .activity-title {
    font-size: 11px;
  }

  .activity-meta {
    font-size: 9px;
  }
}
</style>

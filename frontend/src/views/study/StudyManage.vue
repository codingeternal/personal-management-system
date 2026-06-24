<template>
  <div class="study-manage">
    <el-card class="action-card">
      <template #header>
        <div class="header-title">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <circle cx="12" cy="12" r="10"/>
            <path d="M12 8v4l3 3"/>
          </svg>
          <span>添加学习目标</span>
        </div>
      </template>
      <el-form :inline="true" :model="goalForm" class="study-form">
        <el-form-item label="目标">
          <el-input v-model="goalForm.title" placeholder="学习目标" style="width: 140px" />
        </el-form-item>
        <el-form-item label="目标时长">
          <el-input-number v-model="goalForm.target_hours" :min="0" style="width: 90px" />
        </el-form-item>
        <el-form-item label="截止日期">
          <el-date-picker v-model="goalForm.deadline" type="date" value-format="YYYY-MM-DD" style="width: 120px" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleAddGoal">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="16" height="16">
              <line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/>
            </svg>
            添加
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-row :gutter="16" class="stats-row">
      <el-col :xs="12" :sm="6">
        <div class="stat-box total">
          <div class="stat-icon">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <circle cx="12" cy="12" r="10"/>
              <path d="M12 6v6l4 2"/>
            </svg>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ totalHours }}</div>
            <div class="stat-label">总学习时长(h)</div>
          </div>
        </div>
      </el-col>
      <el-col :xs="12" :sm="6">
        <div class="stat-box month">
          <div class="stat-icon">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <rect x="3" y="4" width="18" height="18" rx="2"/>
              <line x1="16" y1="2" x2="16" y2="6"/>
              <line x1="8" y1="2" x2="8" y2="6"/>
              <line x1="3" y1="10" x2="21" y2="10"/>
            </svg>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ monthHours }}</div>
            <div class="stat-label">本月学习(h)</div>
          </div>
        </div>
      </el-col>
      <el-col :xs="12" :sm="6">
        <div class="stat-box active">
          <div class="stat-icon">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <circle cx="12" cy="12" r="10"/>
              <polyline points="12,6 12,12 16,14"/>
            </svg>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ activeGoals.length }}</div>
            <div class="stat-label">进行中目标</div>
          </div>
        </div>
      </el-col>
      <el-col :xs="12" :sm="6">
        <div class="stat-box completed">
          <div class="stat-icon">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M22 11.08V12a10 10 0 11-5.93-9.14"/>
              <polyline points="22,4 12,14.01 9,11.01"/>
            </svg>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ completedGoals.length }}</div>
            <div class="stat-label">已完成目标</div>
          </div>
        </div>
      </el-col>
    </el-row>

    <!-- 成语学习快捷入口 -->
    <el-row :gutter="16" class="stats-row">
      <el-col :xs="24" :sm="12">
        <div class="stat-box idiom" @click="$router.push('/idiom/quiz')">
          <div class="stat-icon">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M9 11l3 3L22 4"/>
              <path d="M21 12v7a2 2 0 01-2 2H5a2 2 0 01-2-2V5a2 2 0 012-2h11"/>
            </svg>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ idiomStats.total_idioms || 974 }}</div>
            <div class="stat-label">每日成语练习</div>
          </div>
          <div class="stat-arrow">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <polyline points="9,18 15,12 9,6"/>
            </svg>
          </div>
        </div>
      </el-col>
      <el-col :xs="24" :sm="12">
        <div class="stat-box idiom" @click="$router.push('/idiom/calendar')">
          <div class="stat-icon">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <rect x="3" y="4" width="18" height="18" rx="2"/>
              <line x1="16" y1="2" x2="16" y2="6"/>
              <line x1="8" y1="2" x2="8" y2="6"/>
              <line x1="3" y1="10" x2="21" y2="10"/>
            </svg>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ idiomStats.learned || 0 }}</div>
            <div class="stat-label">已学成语 · 学习日历</div>
          </div>
          <div class="stat-arrow">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <polyline points="9,18 15,12 9,6"/>
            </svg>
          </div>
        </div>
      </el-col>
    </el-row>

    <!-- 外部学习资源 -->
    <el-row :gutter="16" class="stats-row">
      <el-col :xs="24" :sm="12">
        <div class="stat-box external" @click="openExternalLearn">
          <div class="stat-icon">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M18 13v6a2 2 0 01-2 2H5a2 2 0 01-2-2V8a2 2 0 012-2h6"/>
              <polyline points="15,3 21,3 21,9"/>
              <line x1="10" y1="14" x2="21" y2="3"/>
            </svg>
          </div>
          <div class="stat-info">
            <div class="stat-value">图灵Python</div>
            <div class="stat-label">外部学习资源</div>
          </div>
          <div class="stat-arrow">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <polyline points="9,18 15,12 9,6"/>
            </svg>
          </div>
        </div>
      </el-col>
      <el-col :xs="24" :sm="12">
        <div class="stat-box sage" @click="$router.push('/sage')">
          <div class="stat-icon">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <circle cx="12" cy="8" r="5"/>
              <path d="M3 21c0-4 4-8 9-8s9 4 9 8"/>
            </svg>
          </div>
          <div class="stat-info">
            <div class="stat-value">智者对话</div>
            <div class="stat-label">与伟人对话学习</div>
          </div>
          <div class="stat-arrow">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <polyline points="9,18 15,12 9,6"/>
            </svg>
          </div>
        </div>
      </el-col>
    </el-row>

    <el-card class="table-card">
      <template #header>
        <div class="header-title">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <circle cx="12" cy="12" r="10"/>
            <path d="M12 8v4l3 3"/>
          </svg>
          <span>学习目标</span>
        </div>
      </template>
      <el-table :data="goals" style="width: 100%">
        <el-table-column prop="title" label="目标" />
        <el-table-column prop="target_hours" label="目标(h)" width="80" />
        <el-table-column prop="deadline" label="截止日期" width="100" />
        <el-table-column prop="status" label="状态" width="80">
          <template #default="{ row }">
            <el-tag :type="statusType[row.status]" effect="dark" size="small">
              {{ statusMap[row.status] }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="120">
          <template #default="{ row }">
            <el-button v-if="row.status === 'in_progress'" type="success" size="small" plain @click="handleComplete(row)">完成</el-button>
            <el-button type="danger" size="small" plain @click="handleDeleteGoal(row.id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-card class="table-card">
      <template #header>
        <div class="header-title">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M2 3h6a4 4 0 014 4v14a3 3 0 00-3-3H2z"/>
            <path d="M22 3h-6a4 4 0 00-4 4v14a3 3 0 013-3h7z"/>
          </svg>
          <span>学习记录</span>
        </div>
      </template>
      <el-form :inline="true" :model="recordForm" class="record-form">
        <el-form-item label="日期">
          <el-date-picker v-model="recordForm.date" type="date" value-format="YYYY-MM-DD" style="width: 120px" />
        </el-form-item>
        <el-form-item label="关联目标">
          <el-select v-model="recordForm.goal_id" placeholder="选择目标" clearable style="width: 130px">
            <el-option v-for="goal in activeGoals" :key="goal.id" :label="goal.title" :value="goal.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="时长(h)">
          <el-input-number v-model="recordForm.hours" :min="0" :precision="1" style="width: 80px" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleAddRecord">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="16" height="16">
              <line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/>
            </svg>
            添加
          </el-button>
        </el-form-item>
      </el-form>
      <el-date-picker v-model="filterDates" type="daterange" value-format="YYYY-MM-DD"
        start-placeholder="开始日期" end-placeholder="结束日期" @change="resetRecordPage" />
      <el-table :data="records" style="width: 100%" :expand-row-keys="expandedRows" row-key="id">
        <el-table-column type="expand" width="50">
          <template #default="{ row }">
            <div class="record-detail" v-if="row.analysis || row.summary">
              <el-card v-if="row.analysis" class="analysis-card">
                <template #header>
                  <span>
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="14" height="14">
                      <path d="M12 2L2 7l10 5 10-5-10-5zM2 17l10 5 10-5M2 12l10 5 10-5"/>
                    </svg>
                    AI 学习分析
                  </span>
                </template>
                <div class="analysis-text">{{ row.analysis }}</div>
              </el-card>
              <el-card v-if="row.summary" class="summary-card">
                <template #header>
                  <span>
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="14" height="14">
                      <path d="M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8z"/>
                      <polyline points="14,2 14,8 20,8"/>
                    </svg>
                    学习总结
                  </span>
                </template>
                <div class="summary-text">{{ row.summary }}</div>
              </el-card>
            </div>
            <el-empty v-else description="暂无 AI 分析" :image-size="60" />
          </template>
        </el-table-column>
        <el-table-column prop="date" label="日期" width="100" />
        <el-table-column prop="hours" label="时长(h)" width="80">
          <template #default="{ row }">
            <span class="hours-value">{{ row.hours }}h</span>
          </template>
        </el-table-column>
        <el-table-column prop="content" label="学习内容" />
        <el-table-column label="操作" width="80">
          <template #default="{ row }">
            <el-button type="danger" size="small" plain @click="handleDeleteRecord(row.id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
      <el-pagination class="pager" background layout="prev, pager, next, total" :total="recordsTotal"
        :page-size="pageSize" v-model:current-page="recordsPage" @current-change="handleRecordPageChange" />
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import api from '../../api/axios'

const getLocalDate = () => {
  const d = new Date()
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
}
const getLocalMonth = () => {
  const d = new Date()
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}`
}
const goals = ref([])
const records = ref([])
const filterDates = ref([])
const recordsPage = ref(1)
const pageSize = 20
const recordsTotal = ref(0)
const idiomStats = ref({})
const expandedRows = ref([])
const goalForm = ref({
  title: '',
  target_hours: 100,
  deadline: '',
  status: 'in_progress'
})
const recordForm = ref({
  date: getLocalDate(),
  goal_id: null,
  hours: 1,
  content: ''
})

// External learning
const externalUrl = 'https://vip.tulingpyton.cn/'

const openExternalLearn = () => {
  window.open(externalUrl, '_blank')
}

const statusMap = { in_progress: '进行中', completed: '已完成', abandoned: '已放弃' }
const statusType = { in_progress: '', completed: 'success', abandoned: 'info' }

const activeGoals = computed(() => goals.value.filter(g => g.status === 'in_progress'))
const completedGoals = computed(() => goals.value.filter(g => g.status === 'completed'))

const totalHours = computed(() => Math.round(records.value.reduce((sum, r) => sum + (r.hours || 0), 0) * 10) / 10)
const monthHours = computed(() => {
  const cm = getLocalMonth()
  return Math.round(records.value.filter(r => r.date.startsWith(cm)).reduce((sum, r) => sum + (r.hours || 0), 0) * 10) / 10
})

const fetchData = async () => {
  try {
    const dates = filterDates.value || []
    const [goalsRes, recordsRes, idiomRes] = await Promise.all([
      api.get('/api/study/goals'),
      api.get('/api/study/records', { params: { offset: (recordsPage.value - 1) * pageSize, limit: pageSize, start_date: dates[0], end_date: dates[1] } }),
      api.get('/api/idiom/progress')
    ])
    goals.value = goalsRes.data
    records.value = recordsRes.data
    recordsTotal.value = Number(recordsRes.headers['x-total-count'] || recordsRes.data.length)
    idiomStats.value = idiomRes.data
  } catch (error) {
    ElMessage.error('获取数据失败')
  }
}

const resetRecordPage = () => { recordsPage.value = 1; fetchData() }
const handleRecordPageChange = currentPage => { recordsPage.value = currentPage; fetchData() }

const handleAddGoal = async () => {
  if (!goalForm.value.title) {
    ElMessage.warning('请输入目标')
    return
  }
  try {
    await api.post('/api/study/goals', goalForm.value)
    ElMessage.success('添加成功')
    fetchData()
    goalForm.value.title = ''
  } catch (error) {
    ElMessage.error('添加失败')
  }
}

const handleComplete = async (goal) => {
  try {
    await api.put(`/api/study/goals/${goal.id}`, { ...goal, status: 'completed' })
    ElMessage.success('目标已完成')
    fetchData()
  } catch (error) {
    ElMessage.error('操作失败')
  }
}

const handleDeleteGoal = async (id) => {
  try {
    await api.delete(`/api/study/goals/${id}`)
    ElMessage.success('删除成功')
    fetchData()
  } catch (error) {
    ElMessage.error('删除失败')
  }
}

const handleAddRecord = async () => {
  try {
    await api.post('/api/study/records', recordForm.value)
    ElMessage.success('添加成功')
    fetchData()
  } catch (error) {
    ElMessage.error('添加失败')
  }
}

const handleDeleteRecord = async (id) => {
  try {
    await api.delete(`/api/study/records/${id}`)
    ElMessage.success('删除成功')
    fetchData()
  } catch (error) {
    ElMessage.error('删除失败')
  }
}

onMounted(fetchData)
</script>

<style scoped>
.study-manage {
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.action-card, .table-card {
  background: var(--bg-card) !important;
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

.study-form :deep(.el-form-item__label),
.record-form :deep(.el-form-item__label) {
  color: var(--text-secondary);
}

.hours-value {
  font-family: 'Orbitron', monospace;
  color: var(--accent-cyan);
}

.record-detail {
  padding: 12px;
}

.analysis-card {
  margin-bottom: 12px;
  background: rgba(0, 212, 255, 0.05) !important;
  border-color: rgba(0, 212, 255, 0.3) !important;
}

.summary-card {
  background: rgba(124, 58, 237, 0.05) !important;
  border-color: rgba(124, 58, 237, 0.3) !important;
}

.analysis-text, .summary-text {
  white-space: pre-wrap;
  line-height: 1.8;
  color: var(--text-secondary);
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

.stat-box.total {
  background: rgba(0, 212, 255, 0.1);
  border-color: rgba(0, 212, 255, 0.3);
}

.stat-box.month {
  background: rgba(124, 58, 237, 0.1);
  border-color: rgba(124, 58, 237, 0.3);
}

.stat-box.active {
  background: rgba(244, 114, 182, 0.1);
  border-color: rgba(244, 114, 182, 0.3);
}

.stat-box.completed {
  background: rgba(103, 194, 58, 0.1);
  border-color: rgba(103, 194, 58, 0.3);
}

.stat-box.idiom {
  background: rgba(244, 114, 192, 0.1);
  border-color: rgba(244, 114, 192, 0.3);
  cursor: pointer;
  transition: all 0.2s;
}

.stat-box.idiom:hover {
  background: rgba(244, 114, 192, 0.2);
  transform: translateY(-2px);
}

.stat-box.idiom .stat-icon { background: rgba(244, 114, 192, 0.2); color: var(--accent-pink); }

.stat-box.external {
  background: rgba(230, 162, 60, 0.1);
  border-color: rgba(230, 162, 60, 0.3);
  cursor: pointer;
  transition: all 0.2s;
}

.stat-box.external:hover {
  background: rgba(230, 162, 60, 0.2);
  transform: translateY(-2px);
}

.stat-box.external .stat-icon { background: rgba(230, 162, 60, 0.2); color: var(--accent-orange); }

.stat-box.sage {
  background: rgba(255, 215, 0, 0.1);
  border-color: rgba(255, 215, 0, 0.3);
  cursor: pointer;
  transition: all 0.2s;
}

.stat-box.sage:hover {
  background: rgba(255, 215, 0, 0.2);
  transform: translateY(-2px);
}

.stat-box.sage .stat-icon { background: rgba(255, 215, 0, 0.2); color: #ffd700; }

.stat-box.idiom .stat-info {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: flex-start;
}

.stat-arrow {
  width: 24px;
  height: 24px;
  color: var(--accent-pink);
}

.stat-arrow svg {
  width: 100%;
  height: 100%;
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

.stat-box.total .stat-icon { background: rgba(0, 212, 255, 0.2); color: var(--accent-cyan); }
.stat-box.month .stat-icon { background: rgba(124, 58, 237, 0.2); color: var(--accent-purple); }
.stat-box.active .stat-icon { background: rgba(244, 114, 182, 0.2); color: var(--accent-pink); }
.stat-box.completed .stat-icon { background: rgba(103, 194, 58, 0.2); color: var(--accent-green); }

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

.record-form {
  margin-bottom: 12px;
  padding-top: 12px;
  border-top: 1px solid rgba(0, 212, 255, 0.2);
}


/* Mobile Responsive */
@media (max-width: 768px) {
  .study-manage {
    padding: 8px;
    gap: 12px;
  }

  .action-card :deep(.el-card__body) {
    padding: 8px;
  }

  .study-form {
    display: flex;
    flex-direction: column;
    gap: 6px;
  }

  .study-form :deep(.el-form-item),
  .record-form :deep(.el-form-item) {
    margin-bottom: 0 !important;
    width: 100%;
  }

  .study-form :deep(.el-form-item__label),
  .record-form :deep(.el-form-item__label) {
    width: 60px !important;
    font-size: 11px !important;
  }

  .study-form :deep(.el-form-item__content),
  .record-form :deep(.el-form-item__content) {
    flex: 1;
  }

  .el-input, .el-select, .el-date-picker {
    width: 100% !important;
  }

  .stats-row {
    margin: 0 !important;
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

  .table-card :deep(.el-card__body) {
    padding: 6px;
  }

  .el-table {
    font-size: 10px !important;
  }

  .el-table :deep(th),
  .el-table :deep(td) {
    padding: 4px 2px !important;
  }

  .record-form {
    flex-direction: column !important;
    gap: 6px;
  }
}
</style>

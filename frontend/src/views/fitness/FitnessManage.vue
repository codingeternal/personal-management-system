<template>
  <div class="fitness-manage">
    <el-card class="action-card">
      <template #header>
        <div class="header-title">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M6.5 6.5L17.5 17.5M6.5 17.5L17.5 6.5M12 12m-9 0a9 9 0 1018 0 9 9 0 10-18 0"/>
          </svg>
          <span>运动记录</span>
        </div>
      </template>
      <el-form :inline="true" :model="recordForm" class="fitness-form">
        <el-form-item label="日期">
          <el-date-picker v-model="recordForm.date" type="date" value-format="YYYY-MM-DD" style="width: 120px" />
        </el-form-item>
        <el-form-item label="时长">
          <el-input-number v-model="recordForm.duration" :min="0" style="width: 100px" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="recordForm.notes" placeholder="训练内容" style="width: 140px" />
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
    </el-card>

    <el-row :gutter="16" class="stats-row">
      <el-col :xs="12" :sm="6">
        <div class="stat-box workouts">
          <div class="stat-icon">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M6.5 6.5L17.5 17.5M6.5 17.5L17.5 6.5M12 12m-9 0a9 9 0 1018 0 9 9 0 10-18 0"/>
            </svg>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ totalWorkouts }}</div>
            <div class="stat-label">训练次数</div>
          </div>
        </div>
      </el-col>
      <el-col :xs="12" :sm="6">
        <div class="stat-box duration">
          <div class="stat-icon">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <circle cx="12" cy="12" r="10"/>
              <path d="M12 6v6l4 2"/>
            </svg>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ totalDuration }}</div>
            <div class="stat-label">总时长(分钟)</div>
          </div>
        </div>
      </el-col>
      <el-col :xs="12" :sm="6">
        <div class="stat-box weight">
          <div class="stat-icon">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M12 2a10 10 0 1010 10H12V2z"/>
            </svg>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ latestWeight || '-' }}</div>
            <div class="stat-label">体重(kg)</div>
          </div>
        </div>
      </el-col>
      <el-col :xs="12" :sm="6">
        <div class="stat-box bodyfat">
          <div class="stat-icon">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M12 2L2 7l10 5 10-5-10-5zM2 17l10 5 10-5M2 12l10 5 10-5"/>
            </svg>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ latestBodyFat || '-' }}</div>
            <div class="stat-label">体脂(%)</div>
          </div>
        </div>
      </el-col>
    </el-row>

    <el-card class="table-card">
      <template #header>
        <div class="header-title">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M6.5 6.5L17.5 17.5M6.5 17.5L17.5 6.5M12 12m-9 0a9 9 0 1018 0 9 9 0 10-18 0"/>
          </svg>
          <span>运动记录</span>
        </div>
      </template>
      <el-date-picker v-model="filterDates" type="daterange" value-format="YYYY-MM-DD"
        start-placeholder="开始日期" end-placeholder="结束日期" @change="resetPages" />
      <el-table :data="records" style="width: 100%">
        <el-table-column prop="date" label="日期" width="110" />
        <el-table-column prop="duration" label="时长(分钟)" width="100">
          <template #default="{ row }">
            <span class="fit-value">{{ row.duration }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="notes" label="备注" />
        <el-table-column label="操作" width="80">
          <template #default="{ row }">
            <el-button type="danger" size="small" plain @click="handleDeleteRecord(row.id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
      <el-pagination class="pager" background layout="prev, pager, next, total" :total="recordsTotal"
        :page-size="pageSize" v-model:current-page="recordsPage" @current-change="handleRecordsPageChange" />
    </el-card>

    <el-card class="table-card">
      <template #header>
        <div class="header-title">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <circle cx="12" cy="12" r="10"/>
            <path d="M12 6v6l4 2"/>
          </svg>
          <span>身体指标</span>
        </div>
      </template>
      <el-table :data="metrics" style="width: 100%">
        <el-table-column prop="date" label="日期" width="110" />
        <el-table-column prop="weight" label="体重(kg)" width="100">
          <template #default="{ row }">
            <span class="fit-value weight">{{ row.weight || '-' }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="body_fat" label="体脂(%)" width="100">
          <template #default="{ row }">
            <span class="fit-value bodyfat">{{ row.body_fat || '-' }}</span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="80">
          <template #default="{ row }">
            <el-button type="danger" size="small" plain @click="handleDeleteMetric(row.id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
      <el-pagination class="pager" background layout="prev, pager, next, total" :total="metricsTotal"
        :page-size="pageSize" v-model:current-page="metricsPage" @current-change="handleMetricsPageChange" />
      <el-form :inline="true" :model="metricForm" class="metric-form">
        <el-form-item label="日期">
          <el-date-picker v-model="metricForm.date" type="date" value-format="YYYY-MM-DD" style="width: 120px" />
        </el-form-item>
        <el-form-item label="体重">
          <el-input-number v-model="metricForm.weight" :min="0" :precision="1" style="width: 100px" />
        </el-form-item>
        <el-form-item label="体脂">
          <el-input-number v-model="metricForm.body_fat" :min="0" :precision="1" style="width: 100px" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleAddMetric">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="16" height="16">
              <line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/>
            </svg>
            添加
          </el-button>
        </el-form-item>
      </el-form>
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

const records = ref([])
const metrics = ref([])
const filterDates = ref([])
const pageSize = 20
const recordsPage = ref(1)
const metricsPage = ref(1)
const recordsTotal = ref(0)
const metricsTotal = ref(0)
const recordForm = ref({
  date: getLocalDate(),
  duration: 60,
  exercises: [],
  notes: ''
})
const metricForm = ref({
  date: getLocalDate(),
  weight: null,
  body_fat: null
})

const totalWorkouts = computed(() => records.value.length)
const totalDuration = computed(() => records.value.reduce((sum, r) => sum + (r.duration || 0), 0))
const latestWeight = computed(() => {
  if (!metrics.value.length) return null
  const sorted = [...metrics.value].sort((a, b) => b.date.localeCompare(a.date))
  return sorted[0]?.weight
})
const latestBodyFat = computed(() => {
  if (!metrics.value.length) return null
  const sorted = [...metrics.value].sort((a, b) => b.date.localeCompare(a.date))
  return sorted[0]?.body_fat
})

const fetchData = async () => {
  try {
    const dates = filterDates.value || []
    const [recordsRes, metricsRes] = await Promise.all([
      api.get('/api/fitness/records', { params: { offset: (recordsPage.value - 1) * pageSize, limit: pageSize, start_date: dates[0], end_date: dates[1] } }),
      api.get('/api/fitness/metrics', { params: { offset: (metricsPage.value - 1) * pageSize, limit: pageSize, start_date: dates[0], end_date: dates[1] } })
    ])
    records.value = recordsRes.data
    metrics.value = metricsRes.data
    recordsTotal.value = Number(recordsRes.headers['x-total-count'] || recordsRes.data.length)
    metricsTotal.value = Number(metricsRes.headers['x-total-count'] || metricsRes.data.length)
  } catch (error) {
    ElMessage.error('获取数据失败')
  }
}

const resetPages = () => { recordsPage.value = 1; metricsPage.value = 1; fetchData() }
const handleRecordsPageChange = currentPage => { recordsPage.value = currentPage; fetchData() }
const handleMetricsPageChange = currentPage => { metricsPage.value = currentPage; fetchData() }

const handleAddRecord = async () => {
  try {
    await api.post('/api/fitness/records', recordForm.value)
    ElMessage.success('添加成功')
    fetchData()
  } catch (error) {
    ElMessage.error('添加失败')
  }
}

const handleDeleteRecord = async (id) => {
  try {
    await api.delete(`/api/fitness/records/${id}`)
    ElMessage.success('删除成功')
    fetchData()
  } catch (error) {
    ElMessage.error('删除失败')
  }
}

const handleAddMetric = async () => {
  try {
    await api.post('/api/fitness/metrics', metricForm.value)
    ElMessage.success('添加成功')
    fetchData()
  } catch (error) {
    ElMessage.error('添加失败')
  }
}

const handleDeleteMetric = async (id) => {
  try {
    await api.delete(`/api/fitness/metrics/${id}`)
    ElMessage.success('删除成功')
    fetchData()
  } catch (error) {
    ElMessage.error('删除失败')
  }
}

onMounted(fetchData)
</script>

<style scoped>
.fitness-manage {
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.action-card, .table-card {
  background: rgba(15, 23, 42, 0.8) !important;
}

.header-title {
  display: flex;
  align-items: center;
  gap: 10px;
  color: #e2e8f0;
  font-weight: 600;
}

.header-title svg {
  width: 20px;
  height: 20px;
  color: var(--accent-green);
}

.fitness-form :deep(.el-form-item__label),
.metric-form :deep(.el-form-item__label) {
  color: #8b9dc3;
}

.fit-value {
  font-family: 'Orbitron', monospace;
  color: #67c23a;
}

.fit-value.weight { color: #00d4ff; }
.fit-value.bodyfat { color: #7c3aed; }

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

.stat-box.workouts {
  background: rgba(103, 194, 58, 0.1);
  border-color: rgba(103, 194, 58, 0.3);
}

.stat-box.duration {
  background: rgba(0, 212, 255, 0.1);
  border-color: rgba(0, 212, 255, 0.3);
}

.stat-box.weight {
  background: rgba(0, 212, 255, 0.1);
  border-color: rgba(0, 212, 255, 0.3);
}

.stat-box.bodyfat {
  background: rgba(124, 58, 237, 0.1);
  border-color: rgba(124, 58, 237, 0.3);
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

.stat-box.workouts .stat-icon { background: rgba(103, 194, 58, 0.2); color: #67c23a; }
.stat-box.duration .stat-icon { background: rgba(0, 212, 255, 0.2); color: #00d4ff; }
.stat-box.weight .stat-icon { background: rgba(0, 212, 255, 0.2); color: #00d4ff; }
.stat-box.bodyfat .stat-icon { background: rgba(124, 58, 237, 0.2); color: #7c3aed; }

.stat-info {
  flex: 1;
}

.stat-value {
  font-size: 20px;
  font-weight: 700;
  font-family: 'Orbitron', monospace;
  color: #e2e8f0;
}

.stat-label {
  font-size: 12px;
  color: #8b9dc3;
  margin-top: 2px;
}

.metric-form {
  margin-top: 12px;
  padding-top: 12px;
  border-top: 1px solid rgba(0, 212, 255, 0.2);
}


/* Mobile Responsive */
@media (max-width: 768px) {
  .fitness-manage {
    padding: 8px;
    gap: 12px;
  }

  .action-card :deep(.el-card__body) {
    padding: 8px;
  }

  .fitness-form {
    display: flex;
    flex-direction: column;
    gap: 6px;
  }

  .fitness-form :deep(.el-form-item),
  .metric-form :deep(.el-form-item) {
    margin-bottom: 0 !important;
    width: 100%;
  }

  .fitness-form :deep(.el-form-item__label),
  .metric-form :deep(.el-form-item__label) {
    width: 50px !important;
    font-size: 11px !important;
  }

  .fitness-form :deep(.el-form-item__content),
  .metric-form :deep(.el-form-item__content) {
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

  .metric-form {
    flex-direction: column !important;
    gap: 6px;
  }
}
</style>

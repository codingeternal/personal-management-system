<template>
  <div class="diet-manage">
    <el-card class="action-card">
      <template #header>
        <div class="card-header">
          <div class="header-title">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M12 2C8 2 5 5 5 9c0 3 2 5.5 4 7.5V20a2 2 0 002 2h2a2 2 0 002-2v-3.5c2-2 4-4.5 4-7.5 0-4-3-7-7-7z"/>
            </svg>
            <span>添加饮食记录</span>
          </div>
        </div>
      </template>
      <el-form :inline="true" :model="form" class="diet-form">
        <el-form-item label="日期">
          <el-date-picker v-model="form.date" type="date" value-format="YYYY-MM-DD" placeholder="选择日期" style="width: 120px" />
        </el-form-item>
        <el-form-item label="餐次">
          <el-select v-model="form.meal_type" placeholder="选择餐次" style="width: 90px">
            <el-option label="早餐" value="breakfast" />
            <el-option label="午餐" value="lunch" />
            <el-option label="晚餐" value="dinner" />
            <el-option label="零食" value="snack" />
          </el-select>
        </el-form-item>
        <el-form-item label="食物">
          <el-input v-model="form.food_name" placeholder="食物名称" style="width: 120px" />
        </el-form-item>
        <el-form-item label="卡路里">
          <el-input-number v-model="form.calories" :min="0" style="width: 100px" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleAdd">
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
        <div class="stat-box calories">
          <div class="stat-icon">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M12 2C8 2 5 5 5 9c0 3 2 5.5 4 7.5V20a2 2 0 002 2h2a2 2 0 002-2v-3.5c2-2 4-4.5 4-7.5 0-4-3-7-7-7z"/>
            </svg>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ totalCalories }}</div>
            <div class="stat-label">摄入卡路里</div>
          </div>
        </div>
      </el-col>
      <el-col :xs="12" :sm="6">
        <div class="stat-box protein">
          <div class="stat-icon">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <circle cx="12" cy="12" r="10"/>
              <path d="M8 12h8M12 8v8"/>
            </svg>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ totalProtein }}g</div>
            <div class="stat-label">蛋白质</div>
          </div>
        </div>
      </el-col>
      <el-col :xs="12" :sm="6">
        <div class="stat-box carbs">
          <div class="stat-icon">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M12 2L2 7l10 5 10-5-10-5z"/>
              <path d="M2 17l10 5 10-5"/>
              <path d="M2 12l10 5 10-5"/>
            </svg>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ totalCarbs }}g</div>
            <div class="stat-label">碳水化合物</div>
          </div>
        </div>
      </el-col>
      <el-col :xs="12" :sm="6">
        <div class="stat-box fat">
          <div class="stat-icon">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M12 2a10 10 0 1010 10H12V2z"/>
            </svg>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ totalFat }}g</div>
            <div class="stat-label">脂肪</div>
          </div>
        </div>
      </el-col>
    </el-row>

    <el-card class="table-card">
      <template #header>
        <div class="card-header">
          <div class="header-title">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M12 2L2 7l10 5 10-5-10-5zM2 17l10 5 10-5M2 12l10 5 10-5"/>
            </svg>
            <span>饮食记录</span>
          </div>
          <el-radio-group v-model="dateRange" size="small">
            <el-radio-button label="today">今日</el-radio-button>
            <el-radio-button label="week">本周</el-radio-button>
            <el-radio-button label="month">本月</el-radio-button>
            <el-radio-button label="all">全部</el-radio-button>
          </el-radio-group>
        </div>
      </template>
      <el-table :data="filteredRecords" style="width: 100%">
        <el-table-column prop="date" label="日期" width="110" />
        <el-table-column prop="meal_type" label="餐次" width="80">
          <template #default="{ row }">
            <el-tag size="small" effect="dark">{{ mealTypeMap[row.meal_type] }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="food_name" label="食物" />
        <el-table-column prop="calories" label="卡路里" width="90">
          <template #default="{ row }">
            <span class="nutrition-value">{{ row.calories || 0 }}</span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="80">
          <template #default="{ row }">
            <el-button type="danger" size="small" plain @click="handleDelete(row.id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
      <el-pagination class="pager" background layout="prev, pager, next, total" :total="totalRecords"
        :page-size="pageSize" v-model:current-page="page" @current-change="handlePageChange" />
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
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

const records = ref([])
const dateRange = ref('today')
const page = ref(1)
const pageSize = 20
const totalRecords = ref(0)
const form = ref({
  date: getLocalDate(),
  meal_type: 'breakfast',
  food_name: '',
  calories: 0,
  protein: 0,
  carbs: 0,
  fat: 0
})

const mealTypeMap = { breakfast: '早餐', lunch: '午餐', dinner: '晚餐', snack: '零食' }

const filteredRecords = computed(() => {
  const todayStr = getLocalDate()
  const weekAgo = new Date()
  weekAgo.setDate(weekAgo.getDate() - 7)
  const weekAgoStr = `${weekAgo.getFullYear()}-${String(weekAgo.getMonth() + 1).padStart(2, '0')}-${String(weekAgo.getDate()).padStart(2, '0')}`
  const monthStr = getLocalMonth()

  if (dateRange.value === 'all') return records.value
  if (dateRange.value === 'today') return records.value.filter(r => r.date === todayStr)
  if (dateRange.value === 'week') {
    return records.value.filter(r => r.date >= weekAgoStr)
  }
  if (dateRange.value === 'month') {
    return records.value.filter(r => r.date.startsWith(monthStr))
  }
  return records.value
})

const totalCalories = computed(() => Math.round(filteredRecords.value.reduce((sum, r) => sum + (r.calories || 0), 0)))
const totalProtein = computed(() => Math.round(filteredRecords.value.reduce((sum, r) => sum + (r.protein || 0), 0)))
const totalCarbs = computed(() => Math.round(filteredRecords.value.reduce((sum, r) => sum + (r.carbs || 0), 0)))
const totalFat = computed(() => Math.round(filteredRecords.value.reduce((sum, r) => sum + (r.fat || 0), 0)))

const fetchRecords = async () => {
  try {
    const params = { offset: (page.value - 1) * pageSize, limit: pageSize }
    const today = getLocalDate()
    if (dateRange.value === 'today') params.start_date = params.end_date = today
    if (dateRange.value === 'week') {
      const start = new Date(); start.setDate(start.getDate() - 7)
      params.start_date = `${start.getFullYear()}-${String(start.getMonth() + 1).padStart(2, '0')}-${String(start.getDate()).padStart(2, '0')}`
      params.end_date = today
    }
    if (dateRange.value === 'month') { params.start_date = `${getLocalMonth()}-01`; params.end_date = today }
    const res = await api.get('/api/diet/', { params })
    records.value = res.data
    totalRecords.value = Number(res.headers['x-total-count'] || res.data.length)
  } catch (error) {
    ElMessage.error('获取数据失败')
  }
}

const handlePageChange = currentPage => { page.value = currentPage; fetchRecords() }

watch(dateRange, () => { page.value = 1; fetchRecords() })

const handleAdd = async () => {
  if (!form.value.food_name) {
    ElMessage.warning('请输入食物名称')
    return
  }
  try {
    await api.post('/api/diet/', form.value)
    ElMessage.success('添加成功')
    fetchRecords()
    form.value.food_name = ''
    form.value.calories = 0
  } catch (error) {
    ElMessage.error('添加失败')
  }
}

const handleDelete = async (id) => {
  try {
    await api.delete(`/api/diet/${id}`)
    ElMessage.success('删除成功')
    fetchRecords()
  } catch (error) {
    ElMessage.error('删除失败')
  }
}

onMounted(fetchRecords)
</script>

<style scoped>
.diet-manage {
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.action-card, .table-card {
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

.diet-form :deep(.el-form-item__label) {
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

.stat-box.calories {
  background: rgba(0, 212, 255, 0.1);
  border-color: rgba(0, 212, 255, 0.3);
}

.stat-box.protein {
  background: rgba(244, 114, 182, 0.1);
  border-color: rgba(244, 114, 182, 0.3);
}

.stat-box.carbs {
  background: rgba(230, 162, 60, 0.1);
  border-color: rgba(230, 162, 60, 0.3);
}

.stat-box.fat {
  background: rgba(103, 194, 58, 0.1);
  border-color: rgba(103, 194, 58, 0.3);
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

.stat-box.calories .stat-icon { background: rgba(0, 212, 255, 0.2); color: var(--accent-cyan); }
.stat-box.protein .stat-icon { background: rgba(244, 114, 182, 0.2); color: var(--accent-pink); }
.stat-box.carbs .stat-icon { background: rgba(230, 162, 60, 0.2); color: var(--accent-orange); }
.stat-box.fat .stat-icon { background: rgba(103, 194, 58, 0.2); color: var(--accent-green); }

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

.nutrition-value {
  font-family: 'Orbitron', monospace;
  color: var(--text-primary);
}

.nutrition-value.protein { color: var(--accent-pink); }
.nutrition-value.carbs { color: var(--accent-orange); }
.nutrition-value.fat { color: var(--accent-green); }


/* Mobile Responsive */
@media (max-width: 768px) {
  .diet-manage {
    padding: 8px;
    gap: 12px;
  }

  .action-card :deep(.el-card__body) {
    padding: 8px;
  }

  .diet-form {
    display: flex;
    flex-direction: column;
    gap: 6px;
  }

  .diet-form :deep(.el-form-item) {
    margin-bottom: 0 !important;
    width: 100%;
  }

  .diet-form :deep(.el-form-item__label) {
    width: 60px !important;
    font-size: 11px !important;
  }

  .diet-form :deep(.el-form-item__content) {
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
}
</style>

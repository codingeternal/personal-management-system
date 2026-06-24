<template>
  <div class="investment-manage">
    <el-card class="action-card">
      <template #header>
        <div class="header-title">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M12 2L2 7l10 5 10-5-10-5zM2 17l10 5 10-5M2 12l10 5 10-5"/>
          </svg>
          <span>添加投资</span>
        </div>
      </template>
      <el-form :model="form" class="investment-form">
        <el-row :gutter="16">
          <el-col :xs="24" :sm="12" :md="6">
            <el-form-item label="名称">
              <el-input v-model="form.name" placeholder="如：苹果股票" />
            </el-form-item>
          </el-col>
          <el-col :xs="24" :sm="12" :md="6">
            <el-form-item label="类型">
              <el-select v-model="form.type" style="width: 100%">
                <el-option label="股票" value="stock" />
                <el-option label="基金" value="fund" />
                <el-option label="债券" value="bond" />
                <el-option label="加密货币" value="crypto" />
                <el-option label="房产" value="real_estate" />
                <el-option label="其他" value="other" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :xs="12" :sm="8" :md="4">
            <el-form-item label="数量">
              <el-input-number v-model="form.amount" :min="0" :precision="2" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :xs="12" :sm="8" :md="4">
            <el-form-item label="成本价">
              <el-input-number v-model="form.cost_basis" :min="0" :precision="2" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :xs="12" :sm="8" :md="4">
            <el-form-item label="现价">
              <el-input-number v-model="form.current_price" :min="0" :precision="2" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :xs="12" :sm="8" :md="4">
            <el-form-item label="日期">
              <el-date-picker v-model="form.purchase_date" type="date" value-format="YYYY-MM-DD" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :xs="24" :sm="8" :md="6" class="form-btn-col">
            <el-form-item>
              <el-button type="primary" @click="handleAdd">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="16" height="16">
                  <line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/>
                </svg>
                添加
              </el-button>
            </el-form-item>
          </el-col>
        </el-row>
      </el-form>
    </el-card>

    <el-row :gutter="16" class="stats-row">
      <el-col :xs="12" :sm="6">
        <div class="stat-box total-value">
          <div class="stat-icon">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <line x1="12" y1="1" x2="12" y2="23"/><path d="M17 5H9.5a3.5 3.5 0 000 7h5a3.5 3.5 0 010 7H6"/>
            </svg>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ totalValue }}</div>
            <div class="stat-label">总价值</div>
          </div>
        </div>
      </el-col>
      <el-col :xs="12" :sm="6">
        <div class="stat-box total-cost">
          <div class="stat-icon">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <rect x="2" y="4" width="20" height="16" rx="2"/><path d="M12 10v4M10 12h4"/>
            </svg>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ totalCost }}</div>
            <div class="stat-label">总成本</div>
          </div>
        </div>
      </el-col>
      <el-col :xs="12" :sm="6">
        <div class="stat-box profit">
          <div class="stat-icon">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <polyline points="23,6 13.5,15.5 8.5,10.5 1,18"/>
              <polyline points="17,6 23,6 23,12"/>
            </svg>
          </div>
          <div class="stat-info">
            <div class="stat-value" :class="profit >= 0 ? 'positive' : 'negative'">{{ profit }}</div>
            <div class="stat-label">总收益</div>
          </div>
        </div>
      </el-col>
      <el-col :xs="12" :sm="6">
        <div class="stat-box return-rate">
          <div class="stat-icon">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/>
            </svg>
          </div>
          <div class="stat-info">
            <div class="stat-value" :class="returnRate >= 0 ? 'positive' : 'negative'">{{ returnRate }}%</div>
            <div class="stat-label">收益率</div>
          </div>
        </div>
      </el-col>
    </el-row>

    <el-card class="table-card">
      <template #header>
        <div class="card-header">
          <div class="header-title">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8z"/>
              <polyline points="14,2 14,8 20,8"/>
            </svg>
            <span>投资记录</span>
          </div>
          <el-button type="primary" size="small" @click="handleAnalyze" :loading="analyzing">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="14" height="14">
              <circle cx="12" cy="12" r="10"/>
              <path d="M12 16v-4M12 8h.01"/>
            </svg>
            AI 分析
          </el-button>
        </div>
      </template>
      <el-table :data="investments" style="width: 100%">
        <el-table-column prop="name" label="名称" min-width="120" />
        <el-table-column prop="type" label="类型" width="100">
          <template #default="{ row }">
            <el-tag :type="getTypeTag(row.type)" size="small">{{ typeMap[row.type] }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="amount" label="数量" width="100" />
        <el-table-column prop="cost_basis" label="成本价" min-width="100">
          <template #default="{ row }">
            <span class="price">${{ row.cost_basis }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="current_price" label="现价" min-width="100">
          <template #default="{ row }">
            <span class="price">${{ row.current_price }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="total_value" label="总价值" min-width="120">
          <template #default="{ row }">
            <span class="value">${{ row.total_value }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="return_rate" label="收益率" min-width="100">
          <template #default="{ row }">
            <span :class="row.return_rate >= 0 ? 'rate-positive' : 'rate-negative'">
              {{ row.return_rate >= 0 ? '+' : '' }}{{ row.return_rate }}%
            </span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="150" fixed="right">
          <template #default="{ row }">
            <el-button size="small" plain @click="handleEdit(row)">编辑</el-button>
            <el-button type="danger" size="small" plain @click="handleDelete(row.id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- AI Analysis Dialog -->
    <el-dialog v-model="showAnalysis" title="AI 投资分析" width="90%" :close-on-click-modal="false">
      <div class="analysis-container" v-loading="analyzing">
        <div class="analysis-section buffet">
          <div class="analysis-header">
            <div class="analyst-icon warren">巴</div>
            <div class="analyst-info">
              <div class="analyst-name">沃伦·巴菲特</div>
              <div class="analyst-title">价值投资大师</div>
            </div>
          </div>
          <div class="analysis-content" v-if="analysisResult.buffet_analysis">{{ analysisResult.buffet_analysis }}</div>
          <div class="analysis-content empty" v-else>暂无分析结果</div>
        </div>
        <div class="analysis-section mongol">
          <div class="analysis-header">
            <div class="analyst-icon charlie">芒</div>
            <div class="analyst-info">
              <div class="analyst-name">查理·芒格</div>
              <div class="analyst-title">多学科思维大师</div>
            </div>
          </div>
          <div class="analysis-content" v-if="analysisResult.mongol_analysis">{{ analysisResult.mongol_analysis }}</div>
          <div class="analysis-content empty" v-else>暂无分析结果</div>
        </div>
      </div>
      <template #footer>
        <div class="portfolio-summary" v-if="analysisResult.portfolio_summary">
          <strong>组合总览：</strong>{{ analysisResult.portfolio_summary }}
        </div>
        <div class="analysis-footer" v-if="!analyzing && cachedAnalysis">
          <el-button type="info" plain @click="handleAnalyze(true)">强制刷新</el-button>
        </div>
      </template>
    </el-dialog>

    <!-- Edit Dialog -->
    <el-dialog v-model="showEdit" title="编辑投资" width="90%">
      <el-form :model="editForm" label-width="70px">
        <el-form-item label="名称">
          <el-input v-model="editForm.name" />
        </el-form-item>
        <el-form-item label="类型">
          <el-select v-model="editForm.type" style="width: 100%">
            <el-option label="股票" value="stock" />
            <el-option label="基金" value="fund" />
            <el-option label="债券" value="bond" />
            <el-option label="加密货币" value="crypto" />
            <el-option label="房产" value="real_estate" />
            <el-option label="其他" value="other" />
          </el-select>
        </el-form-item>
        <el-form-item label="数量">
          <el-input-number v-model="editForm.amount" :min="0" :precision="2" style="width: 100%" />
        </el-form-item>
        <el-form-item label="成本价">
          <el-input-number v-model="editForm.cost_basis" :min="0" :precision="2" style="width: 100%" />
        </el-form-item>
        <el-form-item label="现价">
          <el-input-number v-model="editForm.current_price" :min="0" :precision="2" style="width: 100%" />
        </el-form-item>
        <el-form-item label="日期">
          <el-date-picker v-model="editForm.purchase_date" type="date" value-format="YYYY-MM-DD" style="width: 100%" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="editForm.note" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showEdit = false">取消</el-button>
        <el-button type="primary" @click="handleUpdate">保存</el-button>
      </template>
    </el-dialog>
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
const investments = ref([])
const showAnalysis = ref(false)
const showEdit = ref(false)
const analyzing = ref(false)
const analysisResult = ref({
  buffet_analysis: '',
  mongol_analysis: '',
  portfolio_summary: ''
})
let cachedAnalysis = null

const form = ref({
  name: '',
  type: 'stock',
  amount: 1,
  cost_basis: 0,
  current_price: 0,
  purchase_date: getLocalDate(),
  note: ''
})

const editForm = ref({
  id: null,
  name: '',
  type: 'stock',
  amount: 1,
  cost_basis: 0,
  current_price: 0,
  purchase_date: '',
  note: ''
})

const typeMap = {
  stock: '股票',
  fund: '基金',
  bond: '债券',
  crypto: '加密货币',
  real_estate: '房产',
  other: '其他'
}

const typeTag = {
  stock: 'primary',
  fund: 'success',
  bond: 'warning',
  crypto: 'danger',
  real_estate: 'info',
  other: 'info'
}

const getTypeTag = (type) => typeTag[type] || 'info'

const totalValue = computed(() => {
  const total = investments.value.reduce((sum, inv) => sum + (inv.total_value || 0), 0)
  return '$' + total.toFixed(2)
})

const totalCost = computed(() => {
  const total = investments.value.reduce((sum, inv) => sum + (inv.cost_basis || 0) * (inv.amount || 0), 0)
  return '$' + total.toFixed(2)
})

const profit = computed(() => {
  const cost = investments.value.reduce((sum, inv) => sum + (inv.cost_basis || 0) * (inv.amount || 0), 0)
  const value = investments.value.reduce((sum, inv) => sum + (inv.total_value || 0), 0)
  return (value - cost >= 0 ? '+$' : '-$') + Math.abs(value - cost).toFixed(2)
})

const returnRate = computed(() => {
  const cost = investments.value.reduce((sum, inv) => sum + (inv.cost_basis || 0) * (inv.amount || 0), 0)
  const value = investments.value.reduce((sum, inv) => sum + (inv.total_value || 0), 0)
  if (cost === 0) return 0
  return ((value - cost) / cost * 100).toFixed(2)
})

const fetchInvestments = async () => {
  try {
    const res = await api.get('/api/investments')
    investments.value = res.data
    // Load cached analysis result from any investment that has it
    cachedAnalysis = null
    for (const inv of res.data) {
      if (inv.last_analysis) {
        try {
          cachedAnalysis = JSON.parse(inv.last_analysis)
          break
        } catch (e) {
          // continue
        }
      }
    }
  } catch (error) {
    ElMessage.error('获取投资数据失败')
  }
}

const handleAdd = async () => {
  if (!form.value.name) {
    ElMessage.warning('请输入投资名称')
    return
  }
  try {
    await api.post('/api/investments', form.value)
    ElMessage.success('添加成功')
    fetchInvestments()
    form.value.name = ''
    form.value.amount = 1
    form.value.cost_basis = 0
    form.value.current_price = 0
  } catch (error) {
    ElMessage.error('添加失败')
  }
}

const handleEdit = (row) => {
  editForm.value = {
    id: row.id,
    name: row.name,
    type: row.type,
    amount: row.amount,
    cost_basis: row.cost_basis,
    current_price: row.current_price,
    purchase_date: row.purchase_date,
    note: row.note
  }
  showEdit.value = true
}

const handleUpdate = async () => {
  try {
    await api.put(`/api/investments/${editForm.value.id}`, editForm.value)
    ElMessage.success('更新成功')
    showEdit.value = false
    fetchInvestments()
  } catch (error) {
    ElMessage.error('更新失败')
  }
}

const handleDelete = async (id) => {
  try {
    await api.delete(`/api/investments/${id}`)
    ElMessage.success('删除成功')
    fetchInvestments()
  } catch (error) {
    ElMessage.error('删除失败')
  }
}

const handleAnalyze = async (force = false) => {
  if (investments.value.length === 0) {
    ElMessage.warning('请先添加投资记录')
    return
  }

  // Show cached result immediately without loading
  if (cachedAnalysis && !force) {
    analysisResult.value = cachedAnalysis
    showAnalysis.value = true
    return
  }

  analyzing.value = true
  showAnalysis.value = true
  analysisResult.value = { buffet_analysis: '分析中...', mongol_analysis: '分析中...', portfolio_summary: '' }

  try {
    const res = await api.post('/api/ai/analyze-investments', { force_refresh: force })
    cachedAnalysis = res.data
    analysisResult.value = res.data
    if (res.data.from_cache) {
      ElMessage.info('显示缓存的分析结果')
    } else {
      ElMessage.success('AI 分析已更新')
    }
  } catch (error) {
    analysisResult.value = {
      buffet_analysis: '分析失败，请稍后重试',
      mongol_analysis: '分析失败，请稍后重试',
      portfolio_summary: ''
    }
    ElMessage.error('AI 分析失败')
  } finally {
    analyzing.value = false
  }
}

onMounted(fetchInvestments)
</script>

<style scoped>
.investment-manage {
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 16px;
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

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.action-card, .table-card {
  background: var(--bg-card) !important;
}

.investment-form :deep(.el-form-item__label) {
  color: var(--text-secondary);
}

.investment-form :deep(.el-form-item) {
  margin-bottom: 0;
}

.form-btn-col {
  display: flex;
  align-items: flex-end;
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

.stat-box.total-value {
  background: rgba(0, 212, 255, 0.1);
  border-color: rgba(0, 212, 255, 0.3);
}

.stat-box.total-cost {
  background: rgba(124, 58, 237, 0.1);
  border-color: rgba(124, 58, 237, 0.3);
}

.stat-box.profit {
  background: rgba(103, 194, 58, 0.1);
  border-color: rgba(103, 194, 58, 0.3);
}

.stat-box.return-rate {
  background: rgba(245, 108, 108, 0.1);
  border-color: rgba(245, 108, 108, 0.3);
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

.total-value .stat-icon { background: rgba(0, 212, 255, 0.2); color: var(--accent-cyan); }
.total-cost .stat-icon { background: rgba(124, 58, 237, 0.2); color: var(--accent-purple); }
.profit .stat-icon { background: rgba(103, 194, 58, 0.2); color: var(--accent-green); }
.return-rate .stat-icon { background: rgba(245, 108, 108, 0.2); color: var(--accent-red); }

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

.positive {
  color: var(--accent-green) !important;
}

.negative {
  color: var(--accent-red) !important;
}

.price, .value {
  font-family: 'Orbitron', monospace;
  color: var(--text-primary);
  font-size: 12px;
}

.rate-positive {
  color: var(--accent-green);
  font-family: 'Orbitron', monospace;
}

.rate-negative {
  color: var(--accent-red);
  font-family: 'Orbitron', monospace;
}

/* Analysis Dialog Styles */
.analysis-container {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
  max-height: 70vh;
  overflow-y: auto;
}

.analysis-section {
  padding: 16px;
  border-radius: 12px;
  border: 1px solid;
}

.analysis-section.buffet {
  background: rgba(0, 212, 255, 0.05);
  border-color: rgba(0, 212, 255, 0.3);
}

.analysis-section.mongol {
  background: rgba(124, 58, 237, 0.05);
  border-color: rgba(124, 58, 237, 0.3);
}

.analysis-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 16px;
  padding-bottom: 12px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.analyst-icon {
  width: 44px;
  height: 44px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 18px;
  font-weight: bold;
  color: #fff;
  flex-shrink: 0;
}

.analyst-icon.warren {
  background: linear-gradient(135deg, #00d4ff, #7c3aed);
}

.analyst-icon.charlie {
  background: linear-gradient(135deg, #7c3aed, #f472b6);
}

.analyst-name {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
}

.analyst-title {
  font-size: 12px;
  color: var(--text-secondary);
}

.analysis-content {
  font-size: 13px;
  line-height: 1.8;
  color: #cbd5e1;
  white-space: pre-wrap;
  word-break: break-word;
  overflow-wrap: break-word;
}

.analysis-content.empty {
  color: #64748b;
  font-style: italic;
  text-align: center;
  padding: 40px 0;
}

.portfolio-summary {
  font-size: 13px;
  color: var(--text-secondary);
  padding: 12px;
  background: rgba(15, 23, 42, 0.5);
  border-radius: 8px;
  word-break: break-word;
}

.analysis-footer {
  display: flex;
  justify-content: flex-end;
  margin-top: 12px;
}


/* Mobile Responsive */
@media (max-width: 768px) {
  .investment-manage {
    padding: 8px;
    gap: 12px;
  }

  .action-card :deep(.el-card__body) {
    padding: 8px;
  }

  .investment-form :deep(.el-col) {
    margin-bottom: 8px;
  }

  .investment-form :deep(.el-form-item) {
    margin-bottom: 0;
    width: 100%;
  }

  .investment-form :deep(.el-form-item__label) {
    width: 50px !important;
    font-size: 11px !important;
  }

  .el-input, .el-select, .el-date-picker, .el-input-number {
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
    font-size: 14px !important;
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

  .analysis-container {
    grid-template-columns: 1fr;
  }

  .analysis-section {
    padding: 10px;
  }

  .analysis-header {
    gap: 8px;
    margin-bottom: 10px;
    padding-bottom: 8px;
  }

  .analyst-icon {
    width: 32px;
    height: 32px;
    font-size: 14px;
  }

  .analyst-name {
    font-size: 13px;
  }

  .analyst-title {
    font-size: 10px;
  }

  .analysis-content {
    font-size: 11px;
    line-height: 1.5;
  }

  .portfolio-summary {
    font-size: 11px;
    padding: 8px;
  }
}

/* Desktop Large Screen */
@media (min-width: 1200px) {
  .investment-form :deep(.el-col) {
    max-width: none;
  }
}
</style>
<template>
  <div class="finance-manage">
    <el-card class="action-card">
      <template #header>
        <div class="header-title">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M12 2v20M17 5H9.5a3.5 3.5 0 000 7h5a3.5 3.5 0 010 7H6"/>
          </svg>
          <span>添加交易记录</span>
        </div>
      </template>
      <el-form :inline="true" :model="form" class="finance-form">
        <el-form-item label="类型">
          <el-select v-model="form.type" style="width: 80px">
            <el-option label="收入" value="income" />
            <el-option label="支出" value="expense" />
          </el-select>
        </el-form-item>
        <el-form-item label="日期">
          <el-date-picker v-model="form.date" type="date" value-format="YYYY-MM-DD" style="width: 120px" />
        </el-form-item>
        <el-form-item label="金额">
          <el-input-number v-model="form.amount" :min="0" :precision="2" style="width: 100px" />
        </el-form-item>
        <el-form-item label="类别">
          <el-select v-model="form.category" style="width: 100px">
            <el-option v-for="cat in categories" :key="cat" :label="cat" :value="cat" />
          </el-select>
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="form.note" placeholder="备注" style="width: 120px" />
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
        <div class="stat-box income">
          <div class="stat-icon">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <polyline points="23,6 13.5,15.5 8.5,10.5 1,18"/>
              <polyline points="17,6 23,6 23,12"/>
            </svg>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ monthIncome }}</div>
            <div class="stat-label">本月收入</div>
          </div>
        </div>
      </el-col>
      <el-col :xs="12" :sm="6">
        <div class="stat-box expense">
          <div class="stat-icon">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <polyline points="23,18 13.5,8.5 8.5,13.5 1,6"/>
              <polyline points="17,18 23,18 23,12"/>
            </svg>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ monthExpense }}</div>
            <div class="stat-label">本月支出</div>
          </div>
        </div>
      </el-col>
      <el-col :xs="12" :sm="6">
        <div class="stat-box balance">
          <div class="stat-icon">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <circle cx="12" cy="12" r="10"/>
              <line x1="12" y1="8" x2="12" y2="16"/>
              <line x1="8" y1="12" x2="16" y2="12"/>
            </svg>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ monthBalance }}</div>
            <div class="stat-label">本月结余</div>
          </div>
        </div>
      </el-col>
      <el-col :xs="12" :sm="6">
        <div class="stat-box total">
          <div class="stat-icon">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <rect x="2" y="4" width="20" height="16" rx="2"/>
              <path d="M12 10v4M10 12h4"/>
            </svg>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ totalBalance }}</div>
            <div class="stat-label">账户总额</div>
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
            <span>交易记录</span>
          </div>
          <el-radio-group v-model="dateRange" size="small">
            <el-radio-button label="month">本月</el-radio-button>
            <el-radio-button label="lastMonth">上月</el-radio-button>
            <el-radio-button label="all">全部</el-radio-button>
          </el-radio-group>
        </div>
      </template>
      <el-table :data="transactions" style="width: 100%" table-layout="auto">
        <el-table-column prop="date" label="日期" width="120" />
        <el-table-column prop="type" label="类型" width="80">
          <template #default="{ row }">
            <el-tag :type="row.type === 'income' ? 'success' : 'danger'" effect="dark" size="small">
              {{ row.type === 'income' ? '收入' : '支出' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="amount" label="金额" width="100">
          <template #default="{ row }">
            <span :class="row.type === 'income' ? 'amount-income' : 'amount-expense'">
              {{ row.type === 'income' ? '+' : '-' }}{{ row.amount }}
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="category" label="类别" width="100" />
        <el-table-column prop="note" label="备注" min-width="200" show-overflow-tooltip />
        <el-table-column label="操作" width="80" fixed="right">
          <template #default="{ row }">
            <el-button type="danger" size="small" plain @click="handleDelete(row.id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
      <el-pagination class="pager" background layout="total, sizes, prev, pager, next, jumper"
        :total="totalTransactions" :page-sizes="[20, 50, 100]" v-model:page-size="pageSize"
        v-model:current-page="page" @current-change="handlePageChange" @size-change="handlePageSizeChange" />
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
const getLocalLastMonth = () => {
  const d = new Date()
  d.setMonth(d.getMonth() - 1)
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}`
}
const transactions = ref([])
const dateRange = ref('all')
const page = ref(1)
const pageSize = ref(20)
const totalTransactions = ref(0)
const summary = ref({ month_income: 0, month_expense: 0, month_balance: 0, account_balance: null })
const currentDate = ref(getLocalDate())
const form = ref({
  date: currentDate.value,
  type: 'expense',
  amount: 0,
  category: '餐饮',
  note: ''
})

const categories = ['餐饮', '交通', '购物', '娱乐', '居住', '医疗', '教育', '工资', '奖金', '投资', '其他']

const monthIncome = computed(() => summary.value.month_income)
const monthExpense = computed(() => summary.value.month_expense)
const monthBalance = computed(() => summary.value.month_balance)
const totalBalance = computed(() => summary.value.account_balance ?? monthBalance.value)

const fetchTransactions = async () => {
  try {
    const params = { offset: (page.value - 1) * pageSize.value, limit: pageSize.value }
    const selectedMonth = dateRange.value === 'month' ? getLocalMonth() : dateRange.value === 'lastMonth' ? getLocalLastMonth() : null
    if (selectedMonth) {
      const [year, month] = selectedMonth.split('-').map(Number)
      params.start_date = `${selectedMonth}-01`
      params.end_date = `${selectedMonth}-${String(new Date(year, month, 0).getDate()).padStart(2, '0')}`
    }
    const [res, summaryRes] = await Promise.all([
      api.get('/api/finance/transactions', { params }),
      api.get('/api/finance/summary')
    ])
    transactions.value = res.data
    totalTransactions.value = Number(res.headers['x-total-count'] || res.data.length)
    summary.value = summaryRes.data
  } catch (error) {
    ElMessage.error('获取数据失败')
  }
}

const handlePageChange = currentPage => { page.value = currentPage; fetchTransactions() }
const handlePageSizeChange = size => { pageSize.value = size; page.value = 1; fetchTransactions() }

watch(dateRange, () => { page.value = 1; fetchTransactions() })

const handleAdd = async () => {
  if (!form.value.amount) {
    ElMessage.warning('请输入金额')
    return
  }
  try {
    await api.post('/api/finance/transactions', form.value)
    ElMessage.success('添加成功')
    fetchTransactions()
    form.value.amount = 0
    form.value.note = ''
  } catch (error) {
    ElMessage.error('添加失败')
  }
}

const handleDelete = async (id) => {
  try {
    await api.delete(`/api/finance/transactions/${id}`)
    ElMessage.success('删除成功')
    fetchTransactions()
  } catch (error) {
    ElMessage.error('删除失败')
  }
}

onMounted(fetchTransactions)
</script>

<style scoped>
.finance-manage {
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.action-card, .table-card {
  background: var(--bg-card) !important;
}

.header-title svg {
  color: var(--accent-orange);
}

.finance-form :deep(.el-form-item__label) {
  color: var(--text-secondary);
}

.stat-box.income {
  background: rgba(103, 194, 58, 0.1);
  border-color: rgba(103, 194, 58, 0.3);
}

.stat-box.expense {
  background: rgba(245, 108, 108, 0.1);
  border-color: rgba(245, 108, 108, 0.3);
}

.stat-box.balance {
  background: rgba(0, 212, 255, 0.1);
  border-color: rgba(0, 212, 255, 0.3);
}

.stat-box.total {
  background: rgba(124, 58, 237, 0.1);
  border-color: rgba(124, 58, 237, 0.3);
}

.stat-box.income .stat-icon { background: rgba(103, 194, 58, 0.2); color: var(--accent-green); }
.stat-box.expense .stat-icon { background: rgba(245, 108, 108, 0.2); color: var(--accent-red); }
.stat-box.balance .stat-icon { background: rgba(0, 212, 255, 0.2); color: var(--accent-cyan); }
.stat-box.total .stat-icon { background: rgba(124, 58, 237, 0.2); color: var(--accent-purple); }

.amount-income {
  color: var(--accent-green);
  font-family: 'Orbitron', monospace;
  font-weight: 600;
}

.amount-expense {
  color: var(--accent-red);
  font-family: 'Orbitron', monospace;
  font-weight: 600;
}

.balance-value {
  color: var(--accent-cyan);
  font-family: 'Orbitron', monospace;
}

.balance-empty {
  color: var(--text-secondary);
}

/* Mobile Responsive */
@media (max-width: 768px) {
  .finance-manage {
    padding: 8px;
    gap: 12px;
  }

  .action-card :deep(.el-card__body) {
    padding: 8px;
  }

  .finance-form {
    display: flex;
    flex-direction: column;
    gap: 6px;
  }

  .finance-form :deep(.el-form-item) {
    margin-bottom: 0 !important;
    width: 100%;
  }

  .finance-form :deep(.el-form-item__label) {
    width: 50px !important;
    font-size: 11px !important;
  }

  .finance-form :deep(.el-form-item__content) {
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

  .el-table :deep(.el-table__cell) {
    font-size: 10px;
  }
}
</style>

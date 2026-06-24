<template>
  <div class="todo-manage">
    <el-card class="todo-card">
      <template #header>
        <div class="card-header">
          <div class="header-title">
            <span>新增每日待办</span>
          </div>
          <el-button size="small" plain @click="requestNotificationPermission">开启通知提醒</el-button>
        </div>
      </template>

      <el-form :inline="true" :model="form" class="todo-form">
        <el-form-item label="任务">
          <el-input v-model="form.title" placeholder="今天要完成什么？" style="width: 220px" />
        </el-form-item>
        <el-form-item label="日期">
          <el-date-picker v-model="form.todo_date" type="date" value-format="YYYY-MM-DD" style="width: 140px" />
        </el-form-item>
        <el-form-item label="提醒">
          <el-date-picker v-model="form.remind_at" type="datetime" value-format="YYYY-MM-DDTHH:mm:ss" style="width: 190px" />
        </el-form-item>
        <el-form-item label="优先级">
          <el-select v-model="form.priority" style="width: 100px">
            <el-option label="高" value="high" />
            <el-option label="中" value="medium" />
            <el-option label="低" value="low" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleAdd">添加</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-row :gutter="16" class="stats-row">
      <el-col :xs="12" :sm="6"><div class="stat-box pending"><div><div class="stat-value">{{ summary.today_pending }}</div><div class="stat-label">今日待办</div></div></div></el-col>
      <el-col :xs="12" :sm="6"><div class="stat-box done"><div><div class="stat-value">{{ summary.today_completed }}</div><div class="stat-label">今日完成</div></div></div></el-col>
      <el-col :xs="12" :sm="6"><div class="stat-box overdue"><div><div class="stat-value">{{ summary.overdue }}</div><div class="stat-label">逾期未完成</div></div></div></el-col>
      <el-col :xs="12" :sm="6"><div class="stat-box all"><div><div class="stat-value">{{ total }}</div><div class="stat-label">当前列表</div></div></div></el-col>
    </el-row>

    <el-card class="todo-card">
      <template #header>
        <div class="card-header">
          <div class="header-title"><span>待办列表</span></div>
          <div class="filters">
            <el-date-picker v-model="filterDate" type="date" value-format="YYYY-MM-DD" style="width: 140px" @change="reload" />
            <el-radio-group v-model="statusFilter" size="small" @change="reload">
              <el-radio-button label="pending">待办</el-radio-button>
              <el-radio-button label="completed">已完成</el-radio-button>
              <el-radio-button label="all">全部</el-radio-button>
            </el-radio-group>
          </div>
        </div>
      </template>

      <el-table :data="todos" style="width: 100%">
        <el-table-column prop="title" label="任务" />
        <el-table-column prop="priority" label="优先级" width="90">
          <template #default="{ row }">
            <el-tag :type="priorityType(row.priority)" size="small">{{ priorityText(row.priority) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="todo_date" label="日期" width="120" />
        <el-table-column prop="remind_at" label="提醒时间" width="180">
          <template #default="{ row }">{{ row.remind_at ? formatTime(row.remind_at) : '不提醒' }}</template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="90">
          <template #default="{ row }">
            <el-tag :type="row.status === 'completed' ? 'success' : ''" size="small">
              {{ row.status === 'completed' ? '已完成' : '待办' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="210">
          <template #default="{ row }">
            <el-button v-if="row.status !== 'completed'" size="small" type="success" plain @click="completeTodo(row.id)">完成</el-button>
            <el-button v-if="row.status !== 'completed'" size="small" plain @click="delayTodo(row)">延后1小时</el-button>
            <el-button size="small" type="danger" plain @click="deleteTodo(row.id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import api from '../../api/axios'

const pad = n => String(n).padStart(2, '0')
const toLocalDate = d => `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`
const toLocalDateTime = d => `${toLocalDate(d)}T${pad(d.getHours())}:${pad(d.getMinutes())}:00`
const today = () => toLocalDate(new Date())
const defaultReminder = () => toLocalDateTime(new Date(Date.now() + 60 * 60 * 1000))

const todos = ref([])
const total = ref(0)
const summary = ref({ today_pending: 0, today_completed: 0, today_cancelled: 0, overdue: 0 })
const filterDate = ref(today())
const statusFilter = ref('pending')
const form = ref({
  title: '',
  description: '',
  todo_date: today(),
  priority: 'medium',
  remind_at: defaultReminder()
})

const loadTodos = async () => {
  const res = await api.get('/api/todos/', {
    params: { todo_date: filterDate.value, status: statusFilter.value, limit: 100 }
  })
  todos.value = res.data
  total.value = Number(res.headers['x-total-count'] || res.data.length)
}

const loadSummary = async () => {
  summary.value = (await api.get('/api/todos/summary')).data
}

const reload = async () => {
  try {
    await Promise.all([loadTodos(), loadSummary()])
  } catch (error) {
    ElMessage.error(error.userMessage || '获取待办失败')
  }
}

const handleAdd = async () => {
  if (!form.value.title.trim()) {
    ElMessage.warning('请输入任务内容')
    return
  }
  try {
    await api.post('/api/todos/', form.value)
    ElMessage.success('已添加待办')
    form.value.title = ''
    form.value.remind_at = defaultReminder()
    await reload()
  } catch (error) {
    ElMessage.error(error.userMessage || '添加失败')
  }
}

const completeTodo = async id => {
  await api.post(`/api/todos/${id}/complete`)
  await reload()
}

const delayTodo = async row => {
  const base = row.remind_at ? new Date(row.remind_at) : new Date()
  const next = new Date(base.getTime() + 60 * 60 * 1000)
  await api.put(`/api/todos/${row.id}`, { remind_at: toLocalDateTime(next) })
  ElMessage.success('已延后 1 小时')
  await reload()
}

const deleteTodo = async id => {
  await api.delete(`/api/todos/${id}`)
  await reload()
}

const requestNotificationPermission = async () => {
  if (!('Notification' in window)) {
    ElMessage.warning('当前浏览器不支持系统通知')
    return
  }
  const result = await Notification.requestPermission()
  ElMessage[result === 'granted' ? 'success' : 'warning'](result === 'granted' ? '通知已开启' : '通知未授权')
}

const priorityText = value => ({ high: '高', medium: '中', low: '低' }[value] || value)
const priorityType = value => ({ high: 'danger', medium: 'warning', low: 'info' }[value] || '')
const formatTime = value => new Date(value).toLocaleString('zh-CN', { hour12: false })

onMounted(reload)
</script>

<style scoped>
.todo-manage { padding: 20px; display: flex; flex-direction: column; gap: 16px; }
.todo-card { background: rgba(15, 23, 42, 0.8) !important; }
.todo-form { display: flex; flex-wrap: wrap; gap: 4px; }
.filters { display: flex; align-items: center; gap: 12px; flex-wrap: wrap; }
.stat-box { min-height: 72px; }
.stat-box.pending { background: rgba(0, 212, 255, 0.1); border-color: rgba(0, 212, 255, 0.3); }
.stat-box.done { background: rgba(103, 194, 58, 0.1); border-color: rgba(103, 194, 58, 0.3); }
.stat-box.overdue { background: rgba(245, 108, 108, 0.1); border-color: rgba(245, 108, 108, 0.3); }
.stat-box.all { background: rgba(124, 58, 237, 0.1); border-color: rgba(124, 58, 237, 0.3); }
@media (max-width: 768px) { .todo-manage { padding: 8px; } }
</style>

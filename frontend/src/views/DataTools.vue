<template>
  <div class="data-tools">
    <el-card>
      <template #header><span>建设银行短信同步</span></template>
      <p v-if="smsStatus.available">
        已连接 Phone Link（{{ smsStatus.sender }}），已导入 {{ smsStatus.imported }} 条，跳过 {{ smsStatus.skipped }} 条。
      </p>
      <p v-else>暂未检测到 Phone Link 短信数据库。</p>
      <el-button type="primary" :loading="syncing" @click="syncSms">立即同步</el-button>
      <span v-if="smsStatus.latest" class="sync-time">最近短信：{{ formatTime(smsStatus.latest) }}</span>
    </el-card>
    <el-card>
      <template #header><span>数据安全</span></template>
      <p>备份会保存全部个人记录、学习进度和配置；恢复操作会替换备份中包含的数据。</p>
      <div class="actions">
        <el-button type="primary" @click="downloadBackup">下载 JSON 备份</el-button>
        <label class="restore-button"><input type="file" accept="application/json,.json" @change="restoreBackup" />恢复备份</label>
      </div>
    </el-card>
    <el-card>
      <template #header><span>数据导出</span></template>
      <div class="export-row">
        <el-select v-model="dataset" style="width: 220px">
          <el-option v-for="item in datasets" :key="item.value" :label="item.label" :value="item.value" />
        </el-select>
        <el-button @click="exportData('csv')">导出 CSV</el-button>
        <el-button @click="exportData('xls')">导出 Excel</el-button>
      </div>
      <p>CSV 适合数据分析，Excel 格式适合直接查看和打印。</p>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import api from '../api/axios'

const dataset = ref('diet')
const syncing = ref(false)
const smsStatus = ref({ available: false, sender: '********5533', imported: 0, skipped: 0, latest: null })
const datasets = [
  { value: 'diet', label: '饮食记录' }, { value: 'fitness', label: '健身记录' },
  { value: 'metrics', label: '身体指标' }, { value: 'finance', label: '财务流水' },
  { value: 'study', label: '学习记录' }, { value: 'goals', label: '学习目标' },
  { value: 'investments', label: '投资记录' }
]

const saveBlob = (data, filename, type) => {
  const url = URL.createObjectURL(new Blob([data], { type }))
  const link = document.createElement('a')
  link.href = url
  link.download = filename
  link.click()
  URL.revokeObjectURL(url)
}

const loadSmsStatus = async () => {
  try { smsStatus.value = (await api.get('/api/sms/status')).data }
  catch { smsStatus.value.available = false }
}

const syncSms = async () => {
  syncing.value = true
  try {
    const { data } = await api.post('/api/sms/sync', null, { timeout: 60000 })
    ElMessage.success(`同步完成：新增 ${data.imported} 条，重复 ${data.duplicates} 条`)
    await loadSmsStatus()
  } catch (error) { ElMessage.error(error.userMessage || '短信同步失败') }
  finally { syncing.value = false }
}

const formatTime = value => new Date(value).toLocaleString('zh-CN')

const downloadBackup = async () => {
  try {
    const response = await api.get('/api/data/backup', { responseType: 'blob', timeout: 60000 })
    saveBlob(response.data, `personal-management-backup-${new Date().toISOString().slice(0, 10)}.json`, 'application/json')
    ElMessage.success('备份已下载')
  } catch (error) { ElMessage.error(error.userMessage || '备份失败') }
}

const restoreBackup = async event => {
  const file = event.target.files?.[0]
  if (!file) return
  if (!window.confirm('恢复将替换备份中包含的数据，确定继续吗？')) { event.target.value = ''; return }
  const form = new FormData()
  form.append('file', file)
  try {
    await api.post('/api/data/restore', form, { timeout: 60000 })
    ElMessage.success('数据恢复成功')
  } catch (error) { ElMessage.error(error.userMessage || '恢复失败') }
  finally { event.target.value = '' }
}

const exportData = async format => {
  try {
    const response = await api.get(`/api/data/export/${dataset.value}`, { params: { format }, responseType: 'blob', timeout: 60000 })
    saveBlob(response.data, `${dataset.value}-${new Date().toISOString().slice(0, 10)}.${format}`,
      format === 'csv' ? 'text/csv' : 'application/vnd.ms-excel')
    ElMessage.success('导出完成')
  } catch (error) { ElMessage.error(error.userMessage || '导出失败') }
}

onMounted(loadSmsStatus)
</script>

<style scoped>
.data-tools { display: grid; gap: 20px; padding: 20px; max-width: 900px; }
.data-tools p { color: var(--text-secondary); margin: 8px 0 18px; }
.actions, .export-row { display: flex; align-items: center; gap: 12px; flex-wrap: wrap; }
.restore-button { padding: 9px 15px; border: 1px solid var(--border-glow); border-radius: 4px; color: var(--accent-cyan); cursor: pointer; font-size: 14px; }
.restore-button:hover { background: rgba(0, 212, 255, 0.1); }
.restore-button input { display: none; }
.sync-time { margin-left: 14px; color: var(--text-secondary); font-size: 13px; }
@media (max-width: 768px) { .data-tools { padding: 8px; } }
</style>

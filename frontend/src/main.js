import { createApp } from 'vue'
import { createPinia } from 'pinia'
import {
  ElAside, ElButton, ElCard, ElCol, ElContainer, ElDatePicker, ElDialog, ElEmpty,
  ElForm, ElFormItem, ElHeader, ElImage, ElImageViewer, ElInput, ElInputNumber,
  ElMain, ElMenu, ElMenuItem, ElOption, ElPagination, ElRadioButton, ElRadioGroup,
  ElRow, ElSelect, ElTable, ElTableColumn, ElTag
} from 'element-plus'
import 'element-plus/theme-chalk/base.css'
import 'element-plus/theme-chalk/el-button.css'
import 'element-plus/theme-chalk/el-card.css'
import 'element-plus/theme-chalk/el-container.css'
import 'element-plus/theme-chalk/el-date-picker.css'
import 'element-plus/theme-chalk/el-dialog.css'
import 'element-plus/theme-chalk/el-empty.css'
import 'element-plus/theme-chalk/el-form.css'
import 'element-plus/theme-chalk/el-image.css'
import 'element-plus/theme-chalk/el-image-viewer.css'
import 'element-plus/theme-chalk/el-input.css'
import 'element-plus/theme-chalk/el-input-number.css'
import 'element-plus/theme-chalk/el-menu.css'
import 'element-plus/theme-chalk/el-pagination.css'
import 'element-plus/theme-chalk/el-radio-button.css'
import 'element-plus/theme-chalk/el-radio-group.css'
import 'element-plus/theme-chalk/el-row.css'
import 'element-plus/theme-chalk/el-col.css'
import 'element-plus/theme-chalk/el-select.css'
import 'element-plus/theme-chalk/el-table.css'
import 'element-plus/theme-chalk/el-tag.css'
import 'element-plus/theme-chalk/el-message.css'
import 'element-plus/theme-chalk/el-notification.css'
import App from './App.vue'
import router from './router'

const app = createApp(App)
const components = [
  ElAside, ElButton, ElCard, ElCol, ElContainer, ElDatePicker, ElDialog, ElEmpty,
  ElForm, ElFormItem, ElHeader, ElImage, ElImageViewer, ElInput, ElInputNumber,
  ElMain, ElMenu, ElMenuItem, ElOption, ElPagination, ElRadioButton, ElRadioGroup,
  ElRow, ElSelect, ElTable, ElTableColumn, ElTag
]

components.forEach(component => app.component(component.name, component))
app.use(createPinia())
app.use(router)
app.mount('#app')

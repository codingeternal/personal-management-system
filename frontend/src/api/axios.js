import axios from 'axios'
import { reactive } from 'vue'

export const networkState = reactive({ pending: 0 })

const api = axios.create({
  baseURL: '',
  timeout: 30000
})

api.interceptors.request.use(config => {
  networkState.pending += 1
  return config
})

api.interceptors.response.use(
  response => {
    networkState.pending = Math.max(0, networkState.pending - 1)
    return response
  },
  async error => {
    networkState.pending = Math.max(0, networkState.pending - 1)
    const config = error.config || {}
    const retryable = config.method?.toLowerCase() === 'get' && (!error.response || error.response.status >= 500)
    config.__retryCount = config.__retryCount || 0
    if (retryable && config.__retryCount < 2) {
      config.__retryCount += 1
      await new Promise(resolve => setTimeout(resolve, 400 * config.__retryCount))
      return api(config)
    }
    error.userMessage = error.response?.data?.detail || (error.code === 'ECONNABORTED' ? '请求超时，请稍后重试' : '网络请求失败')
    return Promise.reject(error)
  }
)

export default api

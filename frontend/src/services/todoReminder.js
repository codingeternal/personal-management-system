import { ElNotification } from 'element-plus'
import api from '../api/axios'

let timer = null
const notified = new Set()

const notifyTodo = todo => {
  const body = todo.description || '待办提醒时间到了'
  ElNotification({
    title: `待办提醒：${todo.title}`,
    message: body,
    type: 'warning',
    duration: 0,
    position: 'top-right'
  })
  if ('Notification' in window && Notification.permission === 'granted') {
    new Notification(`待办提醒：${todo.title}`, { body })
  }
}

export const startTodoReminderPolling = () => {
  if (timer) return
  const poll = async () => {
    try {
      const { data } = await api.get('/api/todos/due')
      for (const todo of data) {
        if (notified.has(todo.id)) continue
        notified.add(todo.id)
        notifyTodo(todo)
        await api.post(`/api/todos/${todo.id}/reminded`)
      }
    } catch {
      // Transient reminder checks should not interrupt the user.
    }
  }
  poll()
  timer = window.setInterval(poll, 30000)
}

export const stopTodoReminderPolling = () => {
  if (timer) {
    window.clearInterval(timer)
    timer = null
  }
}

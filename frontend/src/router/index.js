import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/',
    name: 'Dashboard',
    component: () => import('../views/Dashboard.vue')
  },
  {
    path: '/diet',
    name: 'Diet',
    component: () => import('../views/diet/DietManage.vue')
  },
  {
    path: '/fitness',
    name: 'Fitness',
    component: () => import('../views/fitness/FitnessManage.vue')
  },
  {
    path: '/finance',
    name: 'Finance',
    component: () => import('../views/finance/FinanceManage.vue')
  },
  {
    path: '/finance-mentor',
    name: 'FinanceMentor',
    component: () => import('../views/finance/FinanceMentor.vue')
  },
  {
    path: '/todo',
    name: 'Todo',
    component: () => import('../views/todo/TodoManage.vue')
  },
  {
    path: '/study',
    name: 'Study',
    component: () => import('../views/study/StudyManage.vue')
  },
  {
    path: '/investment',
    name: 'Investment',
    component: () => import('../views/investment/InvestmentManage.vue')
  },
  {
    path: '/data',
    name: 'DataTools',
    component: () => import('../views/DataTools.vue')
  },
  {
    path: '/ai',
    name: 'AIChat',
    component: () => import('../views/ai/AiChat.vue')
  },
  {
    path: '/idiom',
    name: 'IdiomChat',
    component: () => import('../views/ai/IdiomChat.vue')
  },
  {
    path: '/idiom/quiz',
    name: 'IdiomQuiz',
    component: () => import('../views/ai/IdiomQuiz.vue')
  },
  {
    path: '/idiom/calendar',
    name: 'IdiomCalendar',
    component: () => import('../views/ai/IdiomCalendar.vue')
  },
  {
    path: '/sage',
    name: 'SageChat',
    component: () => import('../views/sage/SageChat.vue')
  },
  {
    path: '/m',
    name: 'AIMobile',
    component: () => import('../views/ai/AiChatMobile.vue')
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router

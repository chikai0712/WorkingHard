import { createRouter, createWebHistory } from 'vue-router'
import Dashboard from '../views/Dashboard.vue'
import StockDetail from '../views/StockDetail.vue'
import FuturesDashboard from '../views/FuturesDashboard.vue'
import AIJudge from '../views/AIJudge.vue'
import SystemStatus from '../views/SystemStatus.vue'

const routes = [
  {
    path: '/',
    redirect: '/futures'
  },
  {
    path: '/stocks',
    name: 'Dashboard',
    component: Dashboard
  },
  {
    path: '/stock/:symbol',
    name: 'StockDetail',
    component: StockDetail,
    props: true
  },
  {
    path: '/futures',
    name: 'FuturesDashboard',
    component: FuturesDashboard
  },
  {
    path: '/ai',
    name: 'AIJudge',
    component: AIJudge
  },
  {
    path: '/system',
    name: 'SystemStatus',
    component: SystemStatus
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router

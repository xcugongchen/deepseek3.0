import { createRouter, createWebHashHistory } from 'vue-router'
import Dashboard from '../views/Dashboard.vue'
import Funds from '../views/Funds.vue'
import Stocks from '../views/Stocks.vue'
import Returns from '../views/Returns.vue'
import Holdings from '../views/Holdings.vue'

const routes = [
  { path: '/', redirect: '/dashboard' },
  { path: '/dashboard', name: 'Dashboard', component: Dashboard },
  { path: '/funds', name: 'Funds', component: Funds },
  { path: '/stocks', name: 'Stocks', component: Stocks },
  { path: '/returns', name: 'Returns', component: Returns },
  { path: '/holdings', name: 'Holdings', component: Holdings }
]

const router = createRouter({
  history: createWebHashHistory(),
  routes
})

export default router

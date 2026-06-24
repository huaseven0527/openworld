import { createRouter, createWebHistory } from 'vue-router'
import Home from '../views/Home.vue'
import Chat from '../views/Chat.vue'
import Compare from '../views/Compare.vue'

const routes = [
  { path: '/', name: 'Home', component: Home },
  { path: '/chat', name: 'Chat', component: Chat },
  { path: '/compare', name: 'Compare', component: Compare }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router

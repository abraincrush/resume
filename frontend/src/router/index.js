import { createRouter, createWebHistory } from 'vue-router'
import LoginView from '../views/LoginView.vue'
import RegisterView from '../views/RegisterView.vue'
import HomeView from '../views/HomeView.vue'
import HomeView2 from '../views/HomeView2.vue'
import ScreeningView from '../views/ScreeningView.vue'
import EvaluationView from '../views/EvaluationView.vue'
import InterviewView from '../views/InterviewView.vue'

const routes = [
  {
    path: '/',
    name: 'home',
    component: HomeView2
  },
  {
    path: '/login',
    name: 'login',
    component: LoginView
  },
  {
    path: '/register',
    name: 'register',
    component: RegisterView
  },
  {
    path: '/home2',
    name: 'home2',
    component: HomeView2
  },
  {
    path: '/screening',
    name: 'screening',
    component: ScreeningView
  },
  {
    path: '/evaluation',
    name: 'evaluation',
    component: EvaluationView,
    meta: { requiresAuth: true }
  },
  {
    path: '/schedule',
    name: 'Schedule',
    component: () => import('../views/ScheduleView.vue')
  },
  {
    path: '/interview',
    name: 'interview',
    component: InterviewView,
    meta: { requiresAuth: true }
  }
]

const router = createRouter({
  history: createWebHistory(process.env.BASE_URL),
  routes
})

export default router


router.beforeEach((to, from, next) => {
  if (to.path === '/login') {
    next();
  } else {
    const token = sessionStorage.getItem('token');
    if (!token) {
      // 未登录时，将用户想访问的页面保存起来
      next({
        path: '/login',
        query: { redirect: to.fullPath } // 将目标路径放在 query 中
      });
    } else {
      next(); // 已登录，正常访问
    }
  }
});
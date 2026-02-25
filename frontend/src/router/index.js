import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '../stores/user'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('../views/Login.vue')
  },
  {
    path: '/',
    component: () => import('../views/Layout.vue'),
    redirect: '/students',
    children: [
      {
        path: 'students',
        name: 'Students',
        component: () => import('../views/Students.vue')
      },
      {
        path: 'students/:id',
        name: 'StudentDetail',
        component: () => import('../views/StudentDetail.vue')
      },
      {
        path: 'courses',
        name: 'Courses',
        component: () => import('../views/Courses.vue')
      },
      {
        path: 'plans',
        name: 'Plans',
        component: () => import('../views/Plans.vue')
      },
      {
        path: 'plans/:id',
        name: 'PlanDetail',
        component: () => import('../views/PlanDetail.vue')
      },
      {
        path: 'templates',
        name: 'Templates',
        component: () => import('../views/Templates.vue')
      }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  const userStore = useUserStore()
  const token = localStorage.getItem('token')

  if (to.path !== '/login' && !token) {
    next('/login')
  } else if (to.path === '/login' && token) {
    next('/')
  } else {
    next()
  }
})

export default router

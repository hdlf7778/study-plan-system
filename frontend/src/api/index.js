import axios from 'axios'

const api = {
  // Auth
  login: (username, password) => {
    const params = new URLSearchParams()
    params.append('username', username)
    params.append('password', password)
    return axios.post('/auth/login', params)
  },

  // Students
  getStudents: () => axios.get('/students'),
  getStudent: (id) => axios.get(`/students/${id}`),
  createStudent: (data) => axios.post('/students', data),
  updateStudent: (id, data) => axios.put(`/students/${id}`, data),
  deleteStudent: (id) => axios.delete(`/students/${id}`),
  getStudentTimeSlots: (id) => axios.get(`/students/${id}/time-slots`),
  updateTimeSlots: (id, slots) => axios.put(`/students/${id}/time-slots`, slots),

  // Courses
  getCourses: (params) => axios.get('/courses', { params }),
  getCourse: (id) => axios.get(`/courses/${id}`),
  createCourse: (data) => axios.post('/courses', data),
  updateCourse: (id, data) => axios.put(`/courses/${id}`, data),
  deleteCourse: (id) => axios.delete(`/courses/${id}`),
  importCourses: (file) => {
    const formData = new FormData()
    formData.append('file', file)
    return axios.post('/courses/import', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
  },
  downloadCourseTemplate: () => {
    return axios.get('/courses/template/download', {
      responseType: 'blob'
    })
  },

  // Templates
  getTemplates: () => axios.get('/time-templates'),
  getTemplate: (id) => axios.get(`/time-templates/${id}`),
  createTemplate: (data) => axios.post('/time-templates', data),
  updateTemplate: (id, data) => axios.put(`/time-templates/${id}`, data),
  deleteTemplate: (id) => axios.delete(`/time-templates/${id}`),

  // Plans
  getPlans: (params) => axios.get('/plans', { params }),
  getPlan: (id) => axios.get(`/plans/${id}`),
  generatePlan: (data) => axios.post('/plans/generate', data),
  updatePlan: (id, data) => axios.put(`/plans/${id}`, data),
  deletePlan: (id) => axios.delete(`/plans/${id}`),
  addPlanItem: (planId, data) => axios.post(`/plans/${planId}/items`, data),
  updatePlanItem: (itemId, data) => axios.put(`/plans/items/${itemId}`, data),
  deletePlanItem: (itemId) => axios.delete(`/plans/items/${itemId}`),
  exportPlan: (id, format) => {
    return axios.get(`/plans/${id}/export`, {
      params: { format },
      responseType: 'blob'
    })
  }
}

export default api

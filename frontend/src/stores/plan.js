import { defineStore } from 'pinia'
import { ref } from 'vue'
import axios from 'axios'

export const usePlanStore = defineStore('plan', () => {
  const plans = ref([])
  const currentPlan = ref(null)
  const loading = ref(false)

  async function fetchPlans(studentId = null) {
    loading.value = true
    try {
      const params = studentId ? { student_id: studentId } : {}
      const response = await axios.get('/plans', { params })
      plans.value = response.data
    } finally {
      loading.value = false
    }
  }

  async function fetchPlan(id) {
    loading.value = true
    try {
      const response = await axios.get(`/plans/${id}`)
      currentPlan.value = response.data
      return response.data
    } finally {
      loading.value = false
    }
  }

  async function generatePlan(studentId, weekStart, autoFill = true) {
    const response = await axios.post('/plans/generate', {
      student_id: studentId,
      week_start: weekStart,
      auto_fill: autoFill
    })
    plans.value.unshift(response.data)
    return response.data
  }

  async function updatePlan(id, data) {
    const response = await axios.put(`/plans/${id}`, data)
    const index = plans.value.findIndex(p => p.id === id)
    if (index !== -1) {
      plans.value[index] = response.data
    }
    if (currentPlan.value?.id === id) {
      currentPlan.value = response.data
    }
    return response.data
  }

  async function deletePlan(id) {
    await axios.delete(`/plans/${id}`)
    plans.value = plans.value.filter(p => p.id !== id)
    if (currentPlan.value?.id === id) {
      currentPlan.value = null
    }
  }

  async function exportPlan(id, format = 'excel') {
    const response = await axios.get(`/plans/${id}/export`, {
      params: { format },
      responseType: 'blob'
    })

    const url = window.URL.createObjectURL(new Blob([response.data]))
    const link = document.createElement('a')
    link.href = url

    const studentName = currentPlan.value?.student?.name || 'plan'
    const filename = format === 'excel' ? `${studentName}_学习计划.xlsx` : `${studentName}_学习计划.pdf`

    link.setAttribute('download', filename)
    document.body.appendChild(link)
    link.click()
    link.remove()
    window.URL.revokeObjectURL(url)
  }

  return {
    plans,
    currentPlan,
    loading,
    fetchPlans,
    fetchPlan,
    generatePlan,
    updatePlan,
    deletePlan,
    exportPlan
  }
})

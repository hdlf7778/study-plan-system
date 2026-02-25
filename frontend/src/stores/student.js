import { defineStore } from 'pinia'
import { ref } from 'vue'
import axios from 'axios'

export const useStudentStore = defineStore('student', () => {
  const students = ref([])
  const currentStudent = ref(null)
  const loading = ref(false)

  async function fetchStudents() {
    loading.value = true
    try {
      const response = await axios.get('/students')
      students.value = response.data
    } finally {
      loading.value = false
    }
  }

  async function fetchStudent(id) {
    loading.value = true
    try {
      const response = await axios.get(`/students/${id}`)
      currentStudent.value = response.data
      return response.data
    } finally {
      loading.value = false
    }
  }

  async function createStudent(data) {
    const response = await axios.post('/students', data)
    students.value.push(response.data)
    return response.data
  }

  async function updateStudent(id, data) {
    const response = await axios.put(`/students/${id}`, data)
    const index = students.value.findIndex(s => s.id === id)
    if (index !== -1) {
      students.value[index] = response.data
    }
    if (currentStudent.value?.id === id) {
      currentStudent.value = response.data
    }
    return response.data
  }

  async function deleteStudent(id) {
    await axios.delete(`/students/${id}`)
    students.value = students.value.filter(s => s.id !== id)
    if (currentStudent.value?.id === id) {
      currentStudent.value = null
    }
  }

  async function updateTimeSlots(id, slots) {
    const response = await axios.put(`/students/${id}/time-slots`, slots)
    return response.data
  }

  return {
    students,
    currentStudent,
    loading,
    fetchStudents,
    fetchStudent,
    createStudent,
    updateStudent,
    deleteStudent,
    updateTimeSlots
  }
})

<template>
  <el-card>
    <template #header>
      <div class="card-header">
        <span>学生管理</span>
        <el-button type="primary" @click="showDialog = true">添加学生</el-button>
      </div>
    </template>

    <el-table :data="studentStore.students" :loading="studentStore.loading">
      <el-table-column prop="id" label="ID" width="60" />
      <el-table-column prop="name" label="姓名" />
      <el-table-column prop="grade" label="年级" />
      <el-table-column prop="direction_count" label="学科数" width="80" />
      <el-table-column prop="phone" label="电话" />
      <el-table-column prop="email" label="邮箱" />
      <el-table-column label="操作" width="180">
        <template #default="{ row }">
          <el-button type="primary" size="small" @click="viewDetail(row)">详情</el-button>
          <el-button type="danger" size="small" @click="handleDelete(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="showDialog" title="添加学生" width="500px">
      <el-form :model="form" :rules="rules" ref="formRef" label-width="80px">
        <el-form-item label="姓名" prop="name">
          <el-input v-model="form.name" />
        </el-form-item>
        <el-form-item label="年级">
          <el-input v-model="form.grade" />
        </el-form-item>
        <el-form-item label="电话">
          <el-input v-model="form.phone" />
        </el-form-item>
        <el-form-item label="邮箱">
          <el-input v-model="form.email" />
        </el-form-item>
        <el-form-item label="学科方向">
          <el-select v-model="form.direction_ids" multiple placeholder="请选择学科" style="width: 100%">
            <el-option v-for="dir in directions" :key="dir.id" :label="dir.name" :value="dir.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="form.notes" type="textarea" :rows="3" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showDialog = false">取消</el-button>
        <el-button type="primary" @click="handleCreate" :loading="loading">确定</el-button>
      </template>
    </el-dialog>
  </el-card>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useStudentStore } from '../stores/student'
import { ElMessage, ElMessageBox } from 'element-plus'
import axios from 'axios'

const router = useRouter()
const studentStore = useStudentStore()

const showDialog = ref(false)
const loading = ref(false)
const formRef = ref()
const form = ref({
  name: '',
  grade: '',
  phone: '',
  email: '',
  notes: '',
  direction_ids: []
})
const directions = ref([])

const rules = {
  name: [{ required: true, message: '请输入姓名', trigger: 'blur' }]
}

async function fetchDirections() {
  const response = await axios.get('/directions')
  directions.value = response.data
}

async function handleCreate() {
  await formRef.value.validate()
  loading.value = true
  try {
    await studentStore.createStudent(form.value)
    ElMessage.success('添加成功')
    showDialog.value = false
    form.value = { name: '', grade: '', phone: '', email: '', notes: '', direction_ids: [] }
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '添加失败')
  } finally {
    loading.value = false
  }
}

function viewDetail(student) {
  router.push(`/students/${student.id}`)
}

async function handleDelete(student) {
  try {
    await ElMessageBox.confirm(`确定要删除学生"${student.name}"吗?`, '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await studentStore.deleteStudent(student.id)
    ElMessage.success('删除成功')
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error(error.response?.data?.detail || '删除失败')
    }
  }
}

onMounted(() => {
  studentStore.fetchStudents()
  fetchDirections()
})
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>

<template>
  <el-card>
    <template #header>
      <div class="card-header">
        <span>学科方向</span>
        <el-button type="primary" @click="showDialog = true">添加方向</el-button>
      </div>
    </template>

    <el-table :data="directions" :loading="loading">
      <el-table-column prop="id" label="ID" width="60" />
      <el-table-column prop="name" label="名称" />
      <el-table-column prop="description" label="描述" />
      <el-table-column label="操作" width="120">
        <template #default="{ row }">
          <el-button type="primary" size="small" @click="editDirection(row)">编辑</el-button>
          <el-button type="danger" size="small" @click="deleteDirection(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="showDialog" :title="editing ? '编辑方向' : '添加方向'" width="500px">
      <el-form :model="form" :rules="rules" ref="formRef" label-width="80px">
        <el-form-item label="名称" prop="name">
          <el-input v-model="form.name" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="form.description" type="textarea" :rows="3" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="closeDialog">取消</el-button>
        <el-button type="primary" @click="saveDirection" :loading="saving">确定</el-button>
      </template>
    </el-dialog>
  </el-card>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'
import { ElMessage, ElMessageBox } from 'element-plus'

const directions = ref([])
const loading = ref(false)
const showDialog = ref(false)
const editing = ref(false)
const saving = ref(false)
const formRef = ref()

const form = ref({ name: '', description: '' })

const rules = {
  name: [{ required: true, message: '请输入方向名称', trigger: 'blur' }]
}

async function fetchDirections() {
  loading.value = true
  try {
    const response = await axios.get('/directions')
    directions.value = response.data
  } finally {
    loading.value = false
  }
}

async function saveDirection() {
  await formRef.value.validate()
  saving.value = true
  try {
    if (editing.value) {
      await axios.put(`/directions/${form.value.id}`, form.value)
      ElMessage.success('更新成功')
    } else {
      await axios.post('/directions', form.value)
      ElMessage.success('添加成功')
    }
    closeDialog()
    fetchDirections()
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '操作失败')
  } finally {
    saving.value = false
  }
}

function editDirection(direction) {
  editing.value = true
  form.value = { ...direction, id: direction.id }
  showDialog.value = true
}

async function deleteDirection(direction) {
  try {
    await ElMessageBox.confirm(`确定要删除方向"${direction.name}"吗?`, '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await axios.delete(`/directions/${direction.id}`)
    ElMessage.success('删除成功')
    fetchDirections()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

function closeDialog() {
  showDialog.value = false
  editing.value = false
  form.value = { name: '', description: '' }
}

onMounted(() => {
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

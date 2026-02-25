<template>
  <el-card>
    <template #header>
      <div class="card-header">
        <span>课程库</span>
        <el-space>
          <el-upload
            :auto-upload="false"
            :on-change="handleFileChange"
            :show-file-list="false"
            accept=".xlsx,.xls"
          >
            <el-button type="success">Excel 导入</el-button>
          </el-upload>
          <el-button type="primary" @click="downloadTemplate">下载模板</el-button>
          <el-button type="primary" @click="showDialog = true">添加课程</el-button>
        </el-space>
      </div>
    </template>

    <el-form :inline="true">
      <el-form-item label="学科">
        <el-select v-model="filter.direction_id" placeholder="全部" clearable style="width: 150px">
          <el-option v-for="dir in directions" :key="dir.id" :label="dir.name" :value="dir.id" />
        </el-select>
      </el-form-item>
      <el-form-item label="类型">
        <el-select v-model="filter.type" placeholder="全部" clearable style="width: 120px">
          <el-option label="直播课" value="live" />
          <el-option label="录播课" value="video" />
          <el-option label="作业" value="homework" />
          <el-option label="其他" value="other" />
        </el-select>
      </el-form-item>
      <el-form-item>
        <el-button type="primary" @click="fetchCourses">查询</el-button>
      </el-form-item>
    </el-form>

    <el-table :data="courses" :loading="loading">
      <el-table-column prop="id" label="ID" width="60" />
      <el-table-column prop="title" label="课程标题" />
      <el-table-column prop="type" label="类型" width="80">
        <template #default="{ row }">
          <el-tag :type="getTypeColor(row.type)">{{ getTypeName(row.type) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="direction.name" label="学科" width="100" />
      <el-table-column prop="duration" label="时长(分钟)" width="100" />
      <el-table-column prop="live_time" label="直播时间" width="160">
        <template #default="{ row }">
          {{ row.live_time ? formatTime(row.live_time) : '-' }}
        </template>
      </el-table-column>
      <el-table-column label="操作" width="150">
        <template #default="{ row }">
          <el-button type="primary" size="small" @click="editCourse(row)">编辑</el-button>
          <el-button type="danger" size="small" @click="deleteCourse(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="showDialog" :title="editing ? '编辑课程' : '添加课程'" width="600px">
      <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
        <el-form-item label="课程标题" prop="title">
          <el-input v-model="form.title" />
        </el-form-item>
        <el-form-item label="类型" prop="type">
          <el-select v-model="form.type" style="width: 100%">
            <el-option label="直播课" value="live" />
            <el-option label="录播课" value="video" />
            <el-option label="作业" value="homework" />
            <el-option label="其他" value="other" />
          </el-select>
        </el-form-item>
        <el-form-item label="学科方向">
          <el-select v-model="form.direction_id" placeholder="请选择" clearable style="width: 100%">
            <el-option v-for="dir in directions" :key="dir.id" :label="dir.name" :value="dir.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="时长(分钟)">
          <el-input-number v-model="form.duration" :min="1" :max="300" />
        </el-form-item>
        <el-form-item label="直播时间" v-if="form.type === 'live'">
          <el-date-picker
            v-model="form.live_time"
            type="datetime"
            format="YYYY-MM-DD HH:mm"
            value-format="YYYY-MM-DD HH:mm:ss"
          />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="form.description" type="textarea" :rows="3" />
        </el-form-item>
        <el-form-item label="必学">
          <el-switch v-model="form.is_required" :active-value="1" :inactive-value="0" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="closeDialog">取消</el-button>
        <el-button type="primary" @click="saveCourse" :loading="saving">确定</el-button>
      </template>
    </el-dialog>
  </el-card>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'
import { ElMessage, ElMessageBox } from 'element-plus'

const courses = ref([])
const directions = ref([])
const loading = ref(false)
const showDialog = ref(false)
const editing = ref(false)
const saving = ref(false)
const formRef = ref()

const filter = ref({ direction_id: null, type: null })
const form = ref({
  title: '',
  type: 'video',
  direction_id: null,
  duration: 60,
  live_time: null,
  description: '',
  is_required: 1
})

const rules = {
  title: [{ required: true, message: '请输入课程标题', trigger: 'blur' }],
  type: [{ required: true, message: '请选择课程类型', trigger: 'change' }]
}

async function fetchDirections() {
  const response = await axios.get('/directions')
  directions.value = response.data
}

async function fetchCourses() {
  loading.value = true
  try {
    const response = await axios.get('/courses', { params: filter.value })
    courses.value = response.data
  } finally {
    loading.value = false
  }
}

async function saveCourse() {
  await formRef.value.validate()
  saving.value = true
  try {
    if (editing.value) {
      await axios.put(`/courses/${form.value.id}`, form.value)
      ElMessage.success('更新成功')
    } else {
      await axios.post('/courses', form.value)
      ElMessage.success('添加成功')
    }
    closeDialog()
    fetchCourses()
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '操作失败')
  } finally {
    saving.value = false
  }
}

function editCourse(course) {
  editing.value = true
  form.value = { ...course }
  showDialog.value = true
}

async function deleteCourse(course) {
  try {
    await ElMessageBox.confirm(`确定要删除课程"${course.title}"吗?`, '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await axios.delete(`/courses/${course.id}`)
    ElMessage.success('删除成功')
    fetchCourses()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

function closeDialog() {
  showDialog.value = false
  editing.value = false
  form.value = {
    title: '',
    type: 'video',
    direction_id: null,
    duration: 60,
    live_time: null,
    description: '',
    is_required: 1
  }
}

async function handleFileChange(file) {
  const formData = new FormData()
  formData.append('file', file.raw)

  try {
    const response = await axios.post('/courses/import', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
    ElMessage.success(response.data.message)
    if (response.data.errors?.length > 0) {
      ElMessage.warning(`部分导入失败: ${response.data.errors.join(', ')}`)
    }
    fetchCourses()
  } catch (error) {
    ElMessage.error('导入失败')
  }
}

async function downloadTemplate() {
  try {
    const response = await axios.get('/courses/template/download', { responseType: 'blob' })
    const url = window.URL.createObjectURL(new Blob([response.data]))
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', 'course_template.xlsx')
    document.body.appendChild(link)
    link.click()
    link.remove()
  } catch (error) {
    ElMessage.error('下载失败')
  }
}

function getTypeName(type) {
  const map = { live: '直播', video: '录播', homework: '作业', other: '其他' }
  return map[type] || type
}

function getTypeColor(type) {
  const map = { live: 'danger', video: 'primary', homework: 'warning', other: 'info' }
  return map[type] || 'info'
}

function formatTime(time) {
  return new Date(time).toLocaleString('zh-CN')
}

onMounted(() => {
  fetchDirections()
  fetchCourses()
})
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>

<template>
  <el-card>
    <template #header>
      <div class="card-header">
        <span>时间模板</span>
        <el-button type="primary" @click="showDialog = true">新建模板</el-button>
      </div>
    </template>

    <el-table :data="templates" :loading="loading">
      <el-table-column prop="id" label="ID" width="60" />
      <el-table-column prop="name" label="模板名称" />
      <el-table-column prop="description" label="描述" />
      <el-table-column label="时段数" width="80">
        <template #default="{ row }">
          {{ getSlotCount(row.time_slots) }}
        </template>
      </el-table-column>
      <el-table-column label="操作" width="150">
        <template #default="{ row }">
          <el-button type="primary" size="small" @click="editTemplate(row)">编辑</el-button>
          <el-button type="danger" size="small" @click="deleteTemplate(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="showDialog" :title="editing ? '编辑模板' : '新建模板'" width="600px">
      <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
        <el-form-item label="模板名称" prop="name">
          <el-input v-model="form.name" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="form.description" />
        </el-form-item>
        <el-form-item label="时段设置">
          <div class="slots-container">
            <div v-for="(slot, idx) in form.slots" :key="idx" class="slot-row">
              <el-select v-model="slot.day_of_week" placeholder="星期" style="width: 100px">
                <el-option v-for="(name, i) in dayNames" :key="i" :label="name" :value="i" />
              </el-select>
              <el-time-picker
                v-model="slot.start_time"
                format="HH:mm"
                value-format="HH:mm"
                placeholder="开始"
                style="width: 140px"
              />
              <el-time-picker
                v-model="slot.end_time"
                format="HH:mm"
                value-format="HH:mm"
                placeholder="结束"
                style="width: 140px"
              />
              <el-button type="danger" circle @click="removeSlot(idx)" :disabled="form.slots.length <= 1">
                <el-icon><Delete /></el-icon>
              </el-button>
            </div>
            <el-button size="small" @click="addSlot" style="width: 100%">
              <el-icon><Plus /></el-icon> 添加时段
            </el-button>
          </div>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="closeDialog">取消</el-button>
        <el-button type="primary" @click="saveTemplate" :loading="saving">确定</el-button>
      </template>
    </el-dialog>
  </el-card>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'
import { ElMessage, ElMessageBox } from 'element-plus'

const templates = ref([])
const loading = ref(false)
const showDialog = ref(false)
const editing = ref(false)
const saving = ref(false)
const formRef = ref()

const dayNames = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']

const form = ref({
  name: '',
  description: '',
  slots: [{ day_of_week: 0, start_time: '09:00', end_time: '10:00' }]
})

const rules = {
  name: [{ required: true, message: '请输入模板名称', trigger: 'blur' }]
}

async function fetchTemplates() {
  loading.value = true
  try {
    const response = await axios.get('/time-templates')
    templates.value = response.data
  } finally {
    loading.value = false
  }
}

function getSlotCount(timeSlots) {
  if (!timeSlots) return 0
  try {
    const slots = JSON.parse(timeSlots)
    return slots.length
  } catch {
    return 0
  }
}

function addSlot() {
  form.value.slots.push({ day_of_week: 0, start_time: '09:00', end_time: '10:00' })
}

function removeSlot(idx) {
  form.value.slots.splice(idx, 1)
}

async function saveTemplate() {
  await formRef.value.validate()
  saving.value = true
  try {
    const data = {
      name: form.value.name,
      description: form.value.description,
      time_slots: JSON.stringify(form.value.slots)
    }

    if (editing.value) {
      await axios.put(`/time-templates/${form.value.id}`, data)
      ElMessage.success('更新成功')
    } else {
      await axios.post('/time-templates', data)
      ElMessage.success('创建成功')
    }
    closeDialog()
    fetchTemplates()
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '操作失败')
  } finally {
    saving.value = false
  }
}

function editTemplate(template) {
  editing.value = true
  form.value.id = template.id
  form.value.name = template.name
  form.value.description = template.description
  try {
    form.value.slots = JSON.parse(template.time_slots) || [{ day_of_week: 0, start_time: '09:00', end_time: '10:00' }]
  } catch {
    form.value.slots = [{ day_of_week: 0, start_time: '09:00', end_time: '10:00' }]
  }
  showDialog.value = true
}

async function deleteTemplate(template) {
  try {
    await ElMessageBox.confirm(`确定要删除模板"${template.name}"吗?`, '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await axios.delete(`/time-templates/${template.id}`)
    ElMessage.success('删除成功')
    fetchTemplates()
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
    name: '',
    description: '',
    slots: [{ day_of_week: 0, start_time: '09:00', end_time: '10:00' }]
  }
}

onMounted(() => {
  fetchTemplates()
})
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.slots-container {
  max-height: 300px;
  overflow-y: auto;
}

.slot-row {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 10px;
}
</style>

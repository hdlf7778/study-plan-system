<template>
  <div>
    <el-page-header @back="() => $router.back()" :content="`学生详情 - ${student?.name || ''}`" />
    <el-card style="margin-top: 20px">
      <el-descriptions :column="2" border>
        <el-descriptions-item label="姓名">{{ student?.name }}</el-descriptions-item>
        <el-descriptions-item label="年级">{{ student?.grade || '-' }}</el-descriptions-item>
        <el-descriptions-item label="电话">{{ student?.phone || '-' }}</el-descriptions-item>
        <el-descriptions-item label="邮箱">{{ student?.email || '-' }}</el-descriptions-item>
        <el-descriptions-item label="学科方向" :span="2">
          <el-tag v-for="dir in student?.directions" :key="dir.id" style="margin-right: 5px">
            {{ dir.name }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="备注" :span="2">{{ student?.notes || '-' }}</el-descriptions-item>
      </el-descriptions>

      <el-divider>时间设置</el-divider>

      <div class="time-slots-container">
        <div v-for="(slots, day) in groupedSlots" :key="day" class="day-section">
          <h4>{{ dayNames[day] }}</h4>
          <div class="slots">
            <div v-for="(slot, idx) in slots" :key="idx" class="slot-item">
              <el-tag>{{ slot.start_time }} - {{ slot.end_time }}</el-tag>
              <el-button type="danger" size="small" circle @click="deleteSlot(slot.id)">
                <el-icon><Delete /></el-icon>
              </el-button>
            </div>
            <el-button size="small" @click="addSlot(day)" style="margin-top: 10px">
              <el-icon><Plus /></el-icon> 添加时段
            </el-button>
          </div>
        </div>
      </div>

      <el-divider>操作</el-divider>

      <el-space>
        <el-button type="primary" @click="generatePlan">生成学习计划</el-button>
        <el-button @click="showEditDialog = true">编辑学生信息</el-button>
      </el-space>
    </el-card>

    <el-dialog v-model="showSlotDialog" title="添加时段" width="400px">
      <el-form :model="slotForm" label-width="80px">
        <el-form-item label="开始时间">
          <el-time-picker v-model="slotForm.startTime" format="HH:mm" value-format="HH:mm" />
        </el-form-item>
        <el-form-item label="结束时间">
          <el-time-picker v-model="slotForm.endTime" format="HH:mm" value-format="HH:mm" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showSlotDialog = false">取消</el-button>
        <el-button type="primary" @click="saveSlot">确定</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="showEditDialog" title="编辑学生" width="500px">
      <el-form :model="editForm" label-width="80px">
        <el-form-item label="姓名">
          <el-input v-model="editForm.name" />
        </el-form-item>
        <el-form-item label="年级">
          <el-input v-model="editForm.grade" />
        </el-form-item>
        <el-form-item label="电话">
          <el-input v-model="editForm.phone" />
        </el-form-item>
        <el-form-item label="邮箱">
          <el-input v-model="editForm.email" />
        </el-form-item>
        <el-form-item label="学科方向">
          <el-select v-model="editForm.direction_ids" multiple placeholder="请选择学科" style="width: 100%">
            <el-option v-for="dir in directions" :key="dir.id" :label="dir.name" :value="dir.id" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showEditDialog = false">取消</el-button>
        <el-button type="primary" @click="saveEdit">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useStudentStore } from '../stores/student'
import { ElMessage } from 'element-plus'
import axios from 'axios'

const route = useRoute()
const router = useRouter()
const studentStore = useStudentStore()

const student = ref(null)
const directions = ref([])
const showSlotDialog = ref(false)
const showEditDialog = ref(false)
const currentDay = ref(0)

const slotForm = ref({ startTime: '', endTime: '' })
const editForm = ref({ name: '', grade: '', phone: '', email: '', direction_ids: [] })

const dayNames = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']

const groupedSlots = computed(() => {
  const result = {}
  for (let i = 0; i < 7; i++) result[i] = []
  student.value?.time_slots?.forEach(slot => {
    if (!result[slot.day_of_week]) result[slot.day_of_week] = []
    result[slot.day_of_week].push(slot)
  })
  return result
})

async function fetchData() {
  const id = route.params.id
  student.value = await studentStore.fetchStudent(id)
  editForm.value = {
    name: student.value.name,
    grade: student.value.grade,
    phone: student.value.phone,
    email: student.value.email,
    direction_ids: student.value.directions?.map(d => d.id) || []
  }
}

async function fetchDirections() {
  const response = await axios.get('/directions')
  directions.value = response.data
}

function addSlot(day) {
  currentDay.value = day
  slotForm.value = { startTime: '', endTime: '' }
  showSlotDialog.value = true
}

async function saveSlot() {
  try {
    const newSlot = {
      day_of_week: currentDay.value,
      start_time: slotForm.value.startTime,
      end_time: slotForm.value.endTime
    }

    const response = await axios.post(`/students/${student.value.id}/time-slots`, newSlot)
    student.value.time_slots.push(response.data)
    showSlotDialog.value = false
    ElMessage.success('添加成功')
  } catch (error) {
    ElMessage.error('添加失败')
  }
}

async function deleteSlot(slotId) {
  await axios.delete(`/students/${student.value.id}/time-slots/${slotId}`)
  student.value.time_slots = student.value.time_slots.filter(s => s.id !== slotId)
  ElMessage.success('删除成功')
}

async function saveEdit() {
  try {
    await studentStore.updateStudent(student.value.id, editForm.value)
    await fetchData()
    showEditDialog.value = false
    ElMessage.success('更新成功')
  } catch (error) {
    ElMessage.error('更新失败')
  }
}

function generatePlan() {
  router.push({ name: 'Plans', query: { student_id: student.value.id } })
}

onMounted(() => {
  fetchData()
  fetchDirections()
})
</script>

<style scoped>
.time-slots-container {
  display: flex;
  flex-wrap: wrap;
  gap: 20px;
}

.day-section {
  flex: 1;
  min-width: 200px;
  padding: 15px;
  background: #f5f7fa;
  border-radius: 4px;
}

.day-section h4 {
  margin: 0 0 10px 0;
  color: #606266;
}

.slot-item {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 8px;
}
</style>

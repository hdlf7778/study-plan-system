<template>
  <el-card>
    <template #header>
      <div class="card-header">
        <span>学习计划</span>
        <el-button type="primary" @click="showGenerateDialog = true">生成计划</el-button>
      </div>
    </template>

    <el-form :inline="true">
      <el-form-item label="学生">
        <el-select v-model="filter.student_id" placeholder="全部" clearable style="width: 200px">
          <el-option v-for="s in students" :key="s.id" :label="s.name" :value="s.id" />
        </el-select>
      </el-form-item>
      <el-form-item>
        <el-button type="primary" @click="fetchPlans">查询</el-button>
      </el-form-item>
    </el-form>

    <el-table :data="planStore.plans" :loading="planStore.loading">
      <el-table-column prop="id" label="ID" width="60" />
      <el-table-column prop="student.name" label="学生" />
      <el-table-column label="周次" width="200">
        <template #default="{ row }">
          {{ formatWeek(row.week_start) }}
        </template>
      </el-table-column>
      <el-table-column prop="status" label="状态" width="80">
        <template #default="{ row }">
          <el-tag :type="row.status === 'published' ? 'success' : 'info'">
            {{ row.status === 'published' ? '已发布' : '草稿' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="created_at" label="创建时间" width="180">
        <template #default="{ row }">
          {{ formatDate(row.created_at) }}
        </template>
      </el-table-column>
      <el-table-column label="操作" width="200">
        <template #default="{ row }">
          <el-button type="primary" size="small" @click="viewPlan(row)">查看</el-button>
          <el-dropdown @command="(cmd) => handleCommand(cmd, row)">
            <el-button size="small">
              导出 <el-icon class="el-icon--right"><ArrowDown /></el-icon>
            </el-button>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="excel">Excel</el-dropdown-item>
                <el-dropdown-item command="pdf">PDF</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
          <el-button type="danger" size="small" @click="deletePlan(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="showGenerateDialog" title="生成学习计划" width="500px">
      <el-form :model="generateForm" :rules="generateRules" ref="generateFormRef" label-width="100px">
        <el-form-item label="学生" prop="student_id">
          <el-select v-model="generateForm.student_id" placeholder="请选择学生" style="width: 100%">
            <el-option v-for="s in students" :key="s.id" :label="s.name" :value="s.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="开始日期" prop="week_start">
          <el-date-picker
            v-model="generateForm.week_start"
            type="date"
            format="YYYY-MM-DD"
            value-format="YYYY-MM-DDTHH:mm:ss"
          />
        </el-form-item>
        <el-form-item label="自动填充">
          <el-switch v-model="generateForm.auto_fill" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showGenerateDialog = false">取消</el-button>
        <el-button type="primary" @click="generatePlan" :loading="generating">生成</el-button>
      </template>
    </el-dialog>
  </el-card>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { usePlanStore } from '../stores/plan'
import { ElMessage, ElMessageBox } from 'element-plus'
import axios from 'axios'

const router = useRouter()
const planStore = usePlanStore()

const students = ref([])
const showGenerateDialog = ref(false)
const generating = ref(false)
const generateFormRef = ref()

const filter = ref({ student_id: null })
const generateForm = ref({ student_id: null, week_start: getMonday(), auto_fill: true })

const generateRules = {
  student_id: [{ required: true, message: '请选择学生', trigger: 'change' }],
  week_start: [{ required: true, message: '请选择开始日期', trigger: 'change' }]
}

function getMonday() {
  const now = new Date()
  const day = now.getDay()
  const diff = now.getDate() - day + (day === 0 ? -6 : 1)
  return new Date(now.setDate(diff)).toISOString().split('T')[0] + 'T00:00:00'
}

async function fetchStudents() {
  const response = await axios.get('/students')
  students.value = response.data
}

async function fetchPlans() {
  await planStore.fetchPlans(filter.value.student_id)
}

async function generatePlan() {
  await generateFormRef.value.validate()
  generating.value = true
  try {
    const plan = await planStore.generatePlan(
      generateForm.value.student_id,
      generateForm.value.week_start,
      generateForm.value.auto_fill
    )
    ElMessage.success('计划生成成功')
    showGenerateDialog.value = false
    viewPlan(plan)
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '生成失败')
  } finally {
    generating.value = false
  }
}

function viewPlan(plan) {
  router.push(`/plans/${plan.id}`)
}

async function handleCommand(command, plan) {
  planStore.currentPlan = plan
  try {
    await planStore.exportPlan(plan.id, command)
    ElMessage.success('导出成功')
  } catch (error) {
    ElMessage.error('导出失败')
  }
}

async function deletePlan(plan) {
  try {
    await ElMessageBox.confirm(`确定要删除这个计划吗?`, '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await planStore.deletePlan(plan.id)
    ElMessage.success('删除成功')
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error(error.response?.data?.detail || '删除失败')
    }
  }
}

function formatWeek(start) {
  const s = new Date(start)
  const e = new Date(s.getTime() + 6 * 24 * 60 * 60 * 1000)
  return `${s.getMonth() + 1}/${s.getDate()} - ${e.getMonth() + 1}/${e.getDate()}`
}

function formatDate(date) {
  return new Date(date).toLocaleString('zh-CN')
}

onMounted(() => {
  fetchStudents()
  fetchPlans()
})
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>

<template>
  <div>
    <el-page-header @back="() => $router.back()" :content="`学习计划 - ${studentName}`" />

    <el-card style="margin-top: 20px">
      <el-space>
        <el-button type="success" @click="exportExcel">导出 Excel</el-button>
        <el-button type="primary" @click="exportPdf">导出 PDF</el-button>
        <el-tag type="info">{{ formatWeek(plan?.week_start) }}</el-tag>
      </el-space>

      <el-divider />

      <div class="week-grid">
        <div v-for="day in weekDays" :key="day.index" class="day-column">
          <div class="day-header">{{ day.name }}</div>
          <div class="day-items">
            <div
              v-for="item in getDayItems(day.index)"
              :key="item.id"
              class="plan-item"
              :class="{ 'fixed': item.is_fixed }"
            >
              <div class="item-time">{{ item.start_time }} - {{ item.end_time }}</div>
              <div class="item-title">{{ item.title }}</div>
              <div v-if="item.description" class="item-desc">{{ item.description }}</div>
              <el-tag v-if="item.is_fixed" size="small" type="danger">直播</el-tag>
            </div>
            <el-empty v-if="getDayItems(day.index).length === 0" :image-size="40" description="无安排" />
          </div>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { usePlanStore } from '../stores/plan'
import { ElMessage } from 'element-plus'
import axios from 'axios'

const route = useRoute()
const planStore = usePlanStore()

const plan = ref(null)
const studentName = ref('')

const weekDays = [
  { name: '周一', index: 0 },
  { name: '周二', index: 1 },
  { name: '周三', index: 2 },
  { name: '周四', index: 3 },
  { name: '周五', index: 4 },
  { name: '周六', index: 5 },
  { name: '周日', index: 6 }
]

async function fetchData() {
  const id = route.params.id
  plan.value = await planStore.fetchPlan(id)
  if (plan.value.student) {
    studentName.value = plan.value.student.name
  }
}

function getDayItems(dayIndex) {
  return (plan.value?.items || []).filter(item => item.day_of_week === dayIndex)
    .sort((a, b) => a.start_time.localeCompare(b.start_time))
}

async function exportExcel() {
  try {
    await planStore.exportPlan(plan.value.id, 'excel')
    ElMessage.success('导出成功')
  } catch (error) {
    ElMessage.error('导出失败')
  }
}

async function exportPdf() {
  try {
    await planStore.exportPlan(plan.value.id, 'pdf')
    ElMessage.success('导出成功')
  } catch (error) {
    ElMessage.error('导出失败')
  }
}

function formatWeek(start) {
  const s = new Date(start)
  const e = new Date(s.getTime() + 6 * 24 * 60 * 60 * 1000)
  return `${s.getFullYear()}/${s.getMonth() + 1}/${s.getDate()} - ${e.getMonth() + 1}/${e.getDate()}`
}

onMounted(() => {
  fetchData()
})
</script>

<style scoped>
.week-grid {
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  gap: 10px;
  overflow-x: auto;
}

.day-column {
  min-width: 150px;
}

.day-header {
  background: #409eff;
  color: white;
  padding: 10px;
  text-align: center;
  border-radius: 4px 4px 0 0;
  font-weight: bold;
}

.day-items {
  background: #f5f7fa;
  border-radius: 0 0 4px 4px;
  padding: 10px;
  min-height: 400px;
}

.plan-item {
  background: white;
  border-left: 3px solid #409eff;
  padding: 10px;
  margin-bottom: 10px;
  border-radius: 4px;
  box-shadow: 0 1px 3px rgba(0,0,0,0.1);
}

.plan-item.fixed {
  border-left-color: #f56c6c;
  background: #fef0f0;
}

.item-time {
  font-size: 12px;
  color: #909399;
  margin-bottom: 4px;
}

.item-title {
  font-weight: bold;
  margin-bottom: 4px;
}

.item-desc {
  font-size: 12px;
  color: #606266;
}
</style>

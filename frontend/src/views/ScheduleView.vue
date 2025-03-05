<template>
  <el-container class="schedule-container">
    <el-header class="schedule-header">
      <div class="header-left">
        <h1 class="app-title">日程管理</h1>
      </div>
      <div class="header-right">
        <el-radio-group v-model="viewType" size="large">
          <el-radio-button label="calendar">日历视图</el-radio-button>
          <el-radio-button label="memo">备忘录</el-radio-button>
        </el-radio-group>
      </div>
    </el-header>

    <el-main class="schedule-main">
      <!-- 日历视图 -->
      <div v-if="viewType === 'calendar'" class="calendar-view">
        <el-calendar v-model="currentDate">
          <template #dateCell="{ data }">
            <div class="calendar-cell">
              <p>{{ data.day.split('-').slice(2).join('') }}</p>
              <div class="event-list">
                <div v-for="event in getEventsForDate(data.day)" 
                     :key="event.id"
                     class="event-item"
                     :class="event.type">
                  {{ event.title }}
                </div>
              </div>
            </div>
          </template>
        </el-calendar>
      </div>

      <!-- 备忘录视图 -->
      <div v-else class="memo-view">
        <el-card class="memo-list">
          <template #header>
            <div class="memo-header">
              <span>待办事项</span>
              <el-button type="primary" @click="showAddEventDialog">
                <el-icon><Plus /></el-icon>新增事项
              </el-button>
            </div>
          </template>
          <el-timeline>
            <el-timeline-item
              v-for="event in sortedEvents"
              :key="event.id"
              :timestamp="formatDate(event.date)"
              :type="event.type">
              <el-card class="event-card">
                <div class="event-content">
                  <h4>{{ event.title }}</h4>
                  <p>{{ event.description }}</p>
                </div>
                <div class="event-actions">
                  <el-button-group>
                    <el-button size="small" @click="editEvent(event)">
                      <el-icon><Edit /></el-icon>
                    </el-button>
                    <el-button size="small" type="danger" @click="deleteEvent(event)">
                      <el-icon><Delete /></el-icon>
                    </el-button>
                  </el-button-group>
                </div>
              </el-card>
            </el-timeline-item>
          </el-timeline>
        </el-card>
      </div>
    </el-main>

    <!-- 新增/编辑事项对话框 -->
    <el-dialog
      v-model="showEventDialog"
      :title="editingEvent ? '编辑事项' : '新增事项'"
      width="500px">
      <el-form :model="eventForm" ref="eventFormRef" :rules="eventRules">
        <el-form-item label="标题" prop="title">
          <el-input v-model="eventForm.title" />
        </el-form-item>
        <el-form-item label="日期" prop="date">
          <el-date-picker
            v-model="eventForm.date"
            type="datetime"
            placeholder="选择日期和时间" />
        </el-form-item>
        <el-form-item label="类型" prop="type">
          <el-select v-model="eventForm.type">
            <el-option label="面试" value="interview" />
            <el-option label="会议" value="meeting" />
            <el-option label="提醒" value="reminder" />
          </el-select>
        </el-form-item>
        <el-form-item label="描述" prop="description">
          <el-input
            v-model="eventForm.description"
            type="textarea"
            rows="3" />
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="showEventDialog = false">取消</el-button>
          <el-button type="primary" @click="saveEvent">确定</el-button>
        </span>
      </template>
    </el-dialog>
  </el-container>
</template>

<script setup>
import { ref, computed } from 'vue'
import { ElMessage } from 'element-plus'
import { Plus, Edit, Delete, Calendar } from '@element-plus/icons-vue'
import { formatDate } from '@/utils/format'
import api from '@/api'

const viewType = ref('calendar')
const currentDate = ref(new Date())
const showEventDialog = ref(false)
const editingEvent = ref(null)
const events = ref([])

const eventForm = ref({
  title: '',
  date: '',
  type: 'reminder',
  description: ''
})

const eventRules = {
  title: [{ required: true, message: '请输入标题', trigger: 'blur' }],
  date: [{ required: true, message: '请选择日期', trigger: 'change' }],
  type: [{ required: true, message: '请选择类型', trigger: 'change' }]
}

// 按日期排序的事件列表
const sortedEvents = computed(() => {
  return [...events.value].sort((a, b) => new Date(a.date) - new Date(b.date))
})

// 获取指定日期的事件
const getEventsForDate = (date) => {
  return events.value.filter(event => {
    const eventDate = new Date(event.date)
    const targetDate = new Date(date)
    return eventDate.toDateString() === targetDate.toDateString()
  })
}

// 新增/编辑事项
const showAddEventDialog = () => {
  editingEvent.value = null
  eventForm.value = {
    title: '',
    date: new Date(),
    type: 'reminder',
    description: ''
  }
  showEventDialog.value = true
}

const editEvent = (event) => {
  editingEvent.value = event
  eventForm.value = { ...event }
  showEventDialog.value = true
}

const saveEvent = async () => {
  try {
    const eventData = {
      ...eventForm.value,
      date: formatDate(eventForm.value.date)
    }
    
    const response = await (editingEvent.value
      ? api.updateEvent(editingEvent.value.id, eventData)
      : api.createEvent(eventData))

    if (response.data.status === 200) {
      ElMessage.success(editingEvent.value ? '更新成功' : '创建成功')
      fetchEvents()
      showEventDialog.value = false
    }
  } catch (error) {
    ElMessage.error('操作失败，请重试')
  }
}

const deleteEvent = async (event) => {
  try {
    await ElMessageBox.confirm('确定要删除该事项吗？', '提示', {
      type: 'warning'
    })
    
    const response = await api.deleteEvent(event.id)
    if (response.data.status === 200) {
      ElMessage.success('删除成功')
      fetchEvents()
    }
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败，请重试')
    }
  }
}

// 获取事件列表
const fetchEvents = async () => {
  try {
    const response = await api.getEvents()
    if (response.data.status === 200) {
      events.value = response.data.data
    }
  } catch (error) {
    ElMessage.error('获取事件列表失败')
  }
}

onMounted(() => {
  fetchEvents()
})
</script>

<style scoped>
.schedule-container {
  height: 100vh;
  background-color: #f5f7fa;
}

.schedule-header {
  background-color: #fff;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 20px;
}

.schedule-main {
  padding: 20px;
}

.calendar-view {
  background-color: #fff;
  border-radius: 4px;
  padding: 20px;
}

.calendar-cell {
  height: 100%;
  display: flex;
  flex-direction: column;
}

.event-list {
  margin-top: 4px;
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.event-item {
  font-size: 12px;
  padding: 2px 4px;
  border-radius: 2px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.event-item.interview {
  background-color: #e1f3d8;
  color: #67c23a;
}

.event-item.meeting {
  background-color: #fdf6ec;
  color: #e6a23c;
}

.event-item.reminder {
  background-color: #ecf5ff;
  color: #409eff;
}

.memo-view {
  max-width: 800px;
  margin: 0 auto;
}

.memo-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.event-card {
  margin-bottom: 4px;
}

.event-content {
  margin-bottom: 8px;
}

.event-content h4 {
  margin: 0 0 8px;
  color: #303133;
}

.event-content p {
  margin: 0;
  color: #606266;
  font-size: 14px;
}

.event-actions {
  display: flex;
  justify-content: flex-end;
}
</style> 
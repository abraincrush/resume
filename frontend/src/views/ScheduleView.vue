<template>
  <el-container class="schedule-container">
    <!-- 添加左侧边栏 -->
    <el-aside width="300px" class="schedule-aside">
      <div class="aside-header">
        <h3>已分析简历</h3>
        <el-input
          v-model="resumeSearch"
          placeholder="搜索简历..."
          prefix-icon="Search"
          clearable
          @input="handleResumeSearch"
        />
      </div>
      
      <el-scrollbar height="calc(100vh - 120px)">
        <div class="resume-list">
          <el-card v-for="resume in filteredResumes" 
                  :key="resume.id" 
                  class="resume-card"
                  shadow="hover">
            <div class="resume-info">
              <h4>{{ resume.name }}</h4>
              <p class="position">应聘职位: {{ resume.position }}</p>
              <div class="tags">
                <el-tag 
                  v-for="tag in resume.tags" 
                  :key="tag"
                  size="small"
                  :type="getTagType(tag)">
                  {{ tag }}
                </el-tag>
              </div>
            </div>
            <div class="resume-actions">
              <el-button 
                type="primary" 
                size="small"
                @click="scheduleInterview(resume)">
                安排面试
              </el-button>
              <el-button 
                type="info" 
                size="small"
                @click="viewResumeDetail(resume)">
                查看详情
              </el-button>
            </div>
          </el-card>
        </div>
      </el-scrollbar>
    </el-aside>

    <el-container>
      <el-header class="schedule-header">
        <div class="header-left">
          <h1 class="app-title">日程管理</h1>
        </div>
        <div class="header-right">
          <el-input
            v-model="searchQuery"
            placeholder="搜索事件..."
            prefix-icon="Search"
            clearable
            @input="handleSearch"
          />
          <el-select v-model="filterType" multiple placeholder="按类型筛选">
            <el-option label="面试" value="interview" />
            <el-option label="会议" value="meeting" />
            <el-option label="提醒" value="reminder" />
          </el-select>
          <el-radio-group v-model="viewType" size="large">
            <el-radio-button value="calendar">日历视图</el-radio-button>
            <el-radio-button value="memo">备忘录</el-radio-button>
          </el-radio-group>
          <el-dropdown @command="handleExport">
            <el-button type="primary">
              导出 <el-icon class="el-icon--right"><arrow-down /></el-icon>
            </el-button>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="csv">导出为CSV</el-dropdown-item>
                <el-dropdown-item command="ics">导出为ICS</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </el-header>

      <el-main class="schedule-main">
        <template v-if="viewType === 'calendar'">
          <!-- 日历视图 -->
          <div class="calendar-view">
            <div class="calendar-header">
              <el-radio-group v-model="calendarView" size="small">
                <el-radio-button value="month">月</el-radio-button>
                <el-radio-button value="week">周</el-radio-button>
                <el-radio-button value="day">日</el-radio-button>
              </el-radio-group>
              
              <div class="calendar-navigation">
                <el-button-group>
                  <el-button @click="goToPrevious">
                    <el-icon><ArrowLeft /></el-icon>
                  </el-button>
                  <el-button @click="goToToday">今天</el-button>
                  <el-button @click="goToNext">
                    <el-icon><ArrowRight /></el-icon>
                  </el-button>
                </el-button-group>
              </div>
            </div>
            <el-calendar v-model="currentDate">
              <template #dateCell="{ data }">
                <div class="calendar-cell">
                  <p>{{ data.day.split('-').slice(2).join('') }}</p>
                  <div class="event-list">
                    <div v-for="event in getEventsForDate(data.day)" 
                         :key="event.id"
                         class="event-item"
                         :class="event.type"
                         draggable="true"
                         @dragstart="handleDragStart($event, event)"
                         @dragend="handleDragEnd"
                         @drop="handleDrop($event, data.day)"
                         @click="handleEventClick(event)">
                      {{ event.title }}
                    </div>
                  </div>
                </div>
              </template>
            </el-calendar>
          </div>

          <!-- 添加日程统计卡片 -->
          <div class="schedule-stats">
            <el-row :gutter="20">
              <el-col :span="6">
                <el-card shadow="hover">
                  <template #header>今日面试</template>
                  <div class="stats-number">{{ todayInterviews.length }}</div>
                </el-card>
              </el-col>
              <el-col :span="6">
                <el-card shadow="hover">
                  <template #header>本周会议</template>
                  <div class="stats-number">{{ weeklyMeetings.length }}</div>
                </el-card>
              </el-col>
              <el-col :span="6">
                <el-card shadow="hover">
                  <template #header>待处理</template>
                  <div class="stats-number">{{ pendingEvents.length }}</div>
                </el-card>
              </el-col>
              <el-col :span="6">
                <el-card shadow="hover">
                  <template #header>已完成</template>
                  <div class="stats-number">{{ completedEvents.length }}</div>
                </el-card>
              </el-col>
            </el-row>
          </div>
        </template>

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
    </el-container>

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
        <el-form-item label="重复" prop="repeat">
          <el-select v-model="eventForm.repeat">
            <el-option label="不重复" value="none" />
            <el-option label="每天" value="daily" />
            <el-option label="每周" value="weekly" />
            <el-option label="每月" value="monthly" />
            <el-option label="每年" value="yearly" />
          </el-select>
        </el-form-item>
        <el-form-item label="优先级" prop="priority">
          <el-rate v-model="eventForm.priority" :max="3" 
            show-score
            :colors="['#409EFF', '#E6A23C', '#F56C6C']"
          />
        </el-form-item>
        <el-form-item label="标签" prop="tags">
          <el-select v-model="eventForm.tags" multiple>
            <el-option label="工作" value="work" />
            <el-option label="个人" value="personal" />
            <el-option label="重要" value="important" />
            <el-option label="紧急" value="urgent" />
          </el-select>
        </el-form-item>
        <el-form-item label="提醒" prop="reminder">
          <el-select v-model="eventForm.reminder" multiple>
            <el-option label="事件开始时" value="0" />
            <el-option label="5分钟前" value="5" />
            <el-option label="15分钟前" value="15" />
            <el-option label="30分钟前" value="30" />
            <el-option label="1小时前" value="60" />
            <el-option label="1天前" value="1440" />
          </el-select>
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
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Edit, Delete, Calendar, ArrowDown, Search, ArrowLeft, ArrowRight } from '@element-plus/icons-vue'
import { formatDate } from '@/utils/format'
import api from '@/api'
import { useRouter } from 'vue-router'

const calendarView = ref('month')
const viewType = ref('calendar')
const currentDate = ref(new Date())
const showEventDialog = ref(false)
const editingEvent = ref(null)
const events = ref([])
const searchQuery = ref('')
const filterType = ref([])

const eventForm = ref({
  title: '',
  date: '',
  type: 'reminder',
  description: '',
  repeat: 'none',
  priority: 0,
  tags: [],
  reminder: []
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
    description: '',
    repeat: 'none',
    priority: 0,
    tags: [],
    reminder: []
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

const handleDragStart = (e, event) => {
  e.dataTransfer.setData('eventId', event.id)
}

const handleDrop = async (e, newDate) => {
  const eventId = e.dataTransfer.getData('eventId')
  const event = events.value.find(e => e.id === eventId)
  if (event) {
    // 更新事件日期
    await updateEventDate(event, newDate)
  }
}

const handleExport = async (type) => {
  try {
    if (type === 'csv') {
      // 实现 CSV 导出逻辑
      const csvContent = events.value.map(event => 
        `${event.title},${event.date},${event.type},${event.description}`
      ).join('\n')
      
      const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' })
      const link = document.createElement('a')
      link.href = URL.createObjectURL(blob)
      link.download = `schedule_${formatDate(new Date())}.csv`
      link.click()
    } else if (type === 'ics') {
      // 实现 ICS 导出逻辑
      // ... ICS 格式转换和下载逻辑
    }
    ElMessage.success('导出成功')
  } catch (error) {
    ElMessage.error('导出失败，请重试')
  }
}

const handleSearch = () => {
  // 实现搜索逻辑
  const query = searchQuery.value.toLowerCase()
  // 可以根据需要过滤 events
}

// 添加更新事件日期的方法
const updateEventDate = async (event, newDate) => {
  try {
    const updatedEvent = {
      ...event,
      date: newDate
    }
    const response = await api.updateEvent(event.id, updatedEvent)
    if (response.data.status === 200) {
      ElMessage.success('更新成功')
      fetchEvents()
    }
  } catch (error) {
    ElMessage.error('更新失败，请重试')
  }
}

// 添加拖拽结束处理
const handleDragEnd = () => {
  // 可以添加拖拽结束的处理逻辑
}

// 添加简历相关的响应式变量
const resumeSearch = ref('')
const resumes = ref([])
const filteredResumes = computed(() => {
  const search = resumeSearch.value.toLowerCase()
  return resumes.value.filter(resume => 
    resume.name.toLowerCase().includes(search) ||
    resume.position.toLowerCase().includes(search)
  )
})

// 获取简历列表
const fetchResumes = async () => {
  try {
    const response = await api.getResumeList()
    if (response.data.status === 200) {
      // 只获取通过初筛的简历
      const passedResumes = response.data.data.filter(r => r.status === 'passed')
      
      // 获取每个简历的评估结果以获取职位信息
      const resumesWithEvaluation = []
      for (const resume of passedResumes) {
        try {
          const evalResponse = await api.checkEvaluationExists(resume.id)
          if (evalResponse.data.status === 200 && evalResponse.data.data.exists) {
            // 获取评估结果
            const evalDetailResponse = await api.getEvaluationFile(resume.id)
            if (evalDetailResponse.data.status === 200 && evalDetailResponse.data.data.length > 0) {
              const evaluation = evalDetailResponse.data.data[0]
              const evaluationResult = evaluation.evaluationResult
              
              resumesWithEvaluation.push({
                id: resume.id,
                name: resume.name,
                position: evaluationResult.best_fit_position || '待定',
                tags: extractTags(evaluationResult),
                status: resume.status,
                createTime: resume.create_time,
                score: Math.round(evaluationResult.overall_match_score / 10 * 10) / 10
              })
            }
          } else {
            // 没有评估结果的简历
            resumesWithEvaluation.push({
              id: resume.id,
              name: resume.name,
              position: '待评估',
              tags: ['待评估'],
              status: resume.status,
              createTime: resume.create_time
            })
          }
        } catch (error) {
          console.error(`获取简历 ${resume.id} 的评估结果失败:`, error)
        }
      }
      
      resumes.value = resumesWithEvaluation
    }
  } catch (error) {
    console.error('获取简历列表失败:', error)
    ElMessage.error('获取简历列表失败')
  }
}

// 从评估结果中提取标签
const extractTags = (evaluationResult) => {
  const tags = []
  
  // 根据评分添加标签
  if (evaluationResult.overall_match_score >= 80) {
    tags.push('匹配度高')
  }
  
  // 根据技能评估添加标签
  if (evaluationResult.skills_evaluation?.some(skill => skill.score >= 4)) {
    tags.push('技术扎实')
  }
  
  // 根据工作经验添加标签
  if (evaluationResult.work_experiences?.length >= 3) {
    tags.push('经验丰富')
  }
  
  // 根据优势添加标签
  if (evaluationResult.strengths?.length > 0) {
    tags.push('潜力大')
  }
  
  return tags.length > 0 ? tags : ['待定']
}

// 处理简历搜索
const handleResumeSearch = () => {
  // 搜索逻辑已通过 computed 属性实现
}

// 获取标签类型
const getTagType = (tag) => {
  const types = {
    '匹配度高': 'success',
    '技术扎实': 'success',
    '经验丰富': 'warning',
    '潜力大': 'primary',
    '待评估': 'info',
    '待定': 'info',
    // 兼容旧标签
    '技术好': 'success',
    '态度积极': 'info',
    '沟通能力强': 'primary'
  }
  return types[tag] || ''
}

// 安排面试
const scheduleInterview = (resume) => {
  // 跳转到面试辅助页面，传递候选人信息
  router.push({
    name: 'interview',
    query: {
      resumeId: resume.id,
      resumeName: resume.name,
      position: resume.position || '待定'
    }
  })
}

// 查看简历详情
const viewResumeDetail = (resume) => {
  // 实现查看简历详情的逻辑
  // 可以打开新的对话框或跳转到详情页面
}

// 日期导航方法
const goToPrevious = () => {
  const date = new Date(currentDate.value)
  if (calendarView.value === 'month') {
    date.setMonth(date.getMonth() - 1)
  } else if (calendarView.value === 'week') {
    date.setDate(date.getDate() - 7)
  } else {
    date.setDate(date.getDate() - 1)
  }
  currentDate.value = date
}

const goToNext = () => {
  const date = new Date(currentDate.value)
  if (calendarView.value === 'month') {
    date.setMonth(date.getMonth() + 1)
  } else if (calendarView.value === 'week') {
    date.setDate(date.getDate() + 7)
  } else {
    date.setDate(date.getDate() + 1)
  }
  currentDate.value = date
}

const goToToday = () => {
  currentDate.value = new Date()
}

// 统计数据计算
const todayInterviews = computed(() => {
  const today = new Date().toDateString()
  return events.value.filter(event => 
    event.type === 'interview' && 
    new Date(event.date).toDateString() === today
  )
})

const weeklyMeetings = computed(() => {
  const today = new Date()
  const weekStart = new Date(today.setDate(today.getDate() - today.getDay()))
  const weekEnd = new Date(today.setDate(today.getDate() - today.getDay() + 6))
  
  return events.value.filter(event => {
    const eventDate = new Date(event.date)
    return event.type === 'meeting' && 
           eventDate >= weekStart && 
           eventDate <= weekEnd
  })
})

const pendingEvents = computed(() => {
  return events.value.filter(event => !event.completed)
})

const completedEvents = computed(() => {
  return events.value.filter(event => event.completed)
})

// 添加事件完成状态切换
const toggleEventStatus = async (event) => {
  try {
    const updatedEvent = {
      ...event,
      completed: !event.completed
    }
    const response = await api.updateEvent(event.id, updatedEvent)
    if (response.data.status === 200) {
      ElMessage.success('状态更新成功')
      fetchEvents()
    }
  } catch (error) {
    ElMessage.error('更新失败，请重试')
  }
}

// 处理事件点击
const handleEventClick = (event) => {
  if (event.type === 'interview') {
    // 如果是面试事件，跳转到面试辅助页面
    router.push({
      name: 'interview',
      query: {
        interviewId: event.id
      }
    })
  } else {
    // 其他类型事件，打开编辑对话框
    editEvent(event)
  }
}

const router = useRouter()

onMounted(() => {
  fetchEvents()
  fetchResumes()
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

.header-right {
  display: flex;
  align-items: center;
  gap: 16px; /* 增加元素之间的间距 */
}

.header-right .el-input {
  width: 200px; /* 设置搜索框宽度 */
}

.header-right .el-select {
  width: 180px; /* 设置下拉选择框宽度 */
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

.calendar-header {
  margin-bottom: 20px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.calendar-navigation {
  display: flex;
  align-items: center;
  gap: 10px;
}

.schedule-aside {
  background-color: #fff;
  border-right: 1px solid #e6e6e6;
  padding: 20px;
}

.aside-header {
  margin-bottom: 20px;
}

.aside-header h3 {
  margin: 0 0 15px;
  color: #303133;
}

.resume-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.resume-card {
  cursor: pointer;
  transition: all 0.3s;
}

.resume-card:hover {
  transform: translateY(-2px);
}

.resume-info {
  margin-bottom: 12px;
}

.resume-info h4 {
  margin: 0 0 8px;
  color: #303133;
}

.position {
  margin: 0 0 8px;
  color: #606266;
  font-size: 14px;
}

.tags {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-bottom: 12px;
}

.resume-actions {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
}

.schedule-stats {
  margin-top: 20px;
}

.stats-number {
  font-size: 24px;
  font-weight: bold;
  color: #409EFF;
  text-align: center;
}

.completed {
  text-decoration: line-through;
  opacity: 0.6;
}

/* 添加响应式布局支持 */
@media (max-width: 768px) {
  .schedule-container {
    flex-direction: column;
  }
  
  .schedule-aside {
    width: 100% !important;
    height: auto;
    border-right: none;
    border-bottom: 1px solid #e6e6e6;
  }
  
  .schedule-stats .el-col {
    margin-bottom: 10px;
  }
}
</style> 
<template>
  <el-container class="screening-container">
    <!-- 顶部导航 -->
    <el-header class="screening-header">
      <div class="header-left">
        <h1 class="app-title">简历初筛管理</h1>
      </div>
      <div class="header-right">
        <el-button type="primary" @click="showUploadDialog = true">
          <el-icon><Plus /></el-icon>新建评估
        </el-button>
      </div>
    </el-header>

    <el-container class="main-container">
      <!-- 左侧简历列表 -->
      <el-aside width="300px" class="screening-aside">
        <div class="aside-header">
          <el-input
            v-model="searchQuery"
            placeholder="搜索简历..."
            prefix-icon="Search"
            clearable
          />

        </div>

        <div class="resume-list">
          <el-tabs v-model="activeTab">
            <el-tab-pane label="待初筛" name="pending">
              <el-scrollbar>
                <div
                  v-for="resume in pendingResumes"
                  :key="resume.id"
                  class="resume-item"
                  :class="{ active: selectedResumeId === resume.id }"
                  @click="handleResumeSelect(resume)"
                >
                  <el-card shadow="hover">
                    <div class="resume-card-content">
                      <div class="resume-info">
                        <h3>{{ resume.name }}</h3>
                        <p class="resume-date">上传时间：{{ formatDate(resume.create_time) }}</p>
                      </div>
                      <el-tag size="small" type="info">待初筛</el-tag>
                    </div>
                  </el-card>
                </div>
              </el-scrollbar>
            </el-tab-pane>

            <el-tab-pane label="已通过" name="passed">
              <el-scrollbar>
                <div
                  v-for="resume in passedResumes"
                  :key="resume.id"
                  class="resume-item"
                  :class="{ active: selectedResumeId === resume.id }"
                  @click="handleResumeSelect(resume)"
                >
                  <el-card shadow="hover">
                    <div class="resume-card-content">
                      <div class="resume-info">
                        <h3>{{ resume.name }}</h3>
                        <p class="resume-date">初筛时间：{{ formatDate(resume.screening_time) }}</p>
                      </div>
                      <el-tag size="small" type="success">已通过</el-tag>
                    </div>
                  </el-card>
                </div>
              </el-scrollbar>
            </el-tab-pane>

            <el-tab-pane label="未通过" name="failed">
              <el-scrollbar>
                <div
                  v-for="resume in failedResumes"
                  :key="resume.id"
                  class="resume-item"
                  :class="{ active: selectedResumeId === resume.id }"
                  @click="handleResumeSelect(resume)"
                >
                  <el-card shadow="hover">
                    <div class="resume-card-content">
                      <div class="resume-info">
                        <h3>{{ resume.name }}</h3>
                        <p class="resume-date">初筛时间：{{ formatDate(resume.screening_time) }}</p>
                      </div>
                      <el-tag size="small" type="danger">未通过</el-tag>
                    </div>
                  </el-card>
                </div>
              </el-scrollbar>
            </el-tab-pane>
          </el-tabs>
        </div>
      </el-aside>

      <!-- 右侧内容区 -->
      <el-main class="screening-main">
        <div v-if="selectedResume" class="screening-content">
          <div class="resume-detail">
            <div class="resume-header">
              <h2>{{ selectedResume.name }}</h2>
              <div class="resume-meta">
                <el-tag 
                  :type="getStatusType(selectedResume.status)"
                  class="status-tag"
                >
                  {{ getStatusText(selectedResume.status) }}
                </el-tag>
                <span class="upload-time">上传时间：{{ formatDate(selectedResume.create_time) }}</span>
              </div>
            </div>
            <div class="action-buttons">
              <el-button 
                v-if="selectedResume.status === 'pending'"
                type="primary" 
                @click="handleScreen"
              >
                开始初筛
              </el-button>
              <el-button 
                v-else
                type="warning" 
                @click="handleRescreen"
              >
                重新初筛
              </el-button>
            </div>
          </div>

          <!-- 初筛结果展示 -->
          <div v-if="selectedResume.screening_result" class="screening-result">
            <el-card class="result-card">
              <template #header>
                <div class="card-header">
                  <span>初筛结果</span>
                  <el-tag :type="selectedResume.screening_result.passed ? 'success' : 'danger'">
                    {{ selectedResume.screening_result.passed ? '通过' : '未通过' }}
                  </el-tag>
                </div>
              </template>
              <div class="result-content">
                <!-- 教育背景匹配 -->
                <div class="result-item">
                  <div class="item-header">
                    <span class="item-title">教育背景</span>
                    <el-tag 
                      :type="selectedResume.screening_result.education_match ? 'success' : 'danger'"
                      size="small"
                    >
                      {{ selectedResume.screening_result.education_match ? '符合' : '不符合' }}
                    </el-tag>
                  </div>
                  <p class="item-detail">{{ selectedResume.screening_result.education_reason || '无详细说明' }}</p>
                </div>

                <!-- 工作经验匹配 -->
                <div class="result-item">
                  <div class="item-header">
                    <span class="item-title">工作经验</span>
                    <el-tag 
                      :type="selectedResume.screening_result.experience_match ? 'success' : 'danger'"
                      size="small"
                    >
                      {{ selectedResume.screening_result.experience_match ? '符合' : '不符合' }}
                    </el-tag>
                  </div>
                  <p class="item-detail">{{ selectedResume.screening_result.experience_reason || '无详细说明' }}</p>
                </div>

                <!-- 自定义要求匹配 -->
                <div class="result-item" v-if="selectedResume.screening_result.custom_requirements_match">
                  <div class="item-header">
                    <span class="item-title">自定义要求</span>
                  </div>
                  <div class="custom-requirements-list">
                    <div 
                      v-for="(item, index) in selectedResume.screening_result.custom_requirements_match" 
                      :key="index"
                      class="custom-requirement-item"
                    >
                      <el-tag 
                        :type="item.match ? 'success' : 'danger'"
                        size="small"
                      >
                        {{ item.requirement }}
                      </el-tag>
                      <p class="item-detail">{{ item.reason || '无详细说明' }}</p>
                    </div>
                  </div>
                </div>

                <!-- 总体评价 -->
                <div class="result-item">
                  <div class="item-header">
                    <span class="item-title">总体评价</span>
                  </div>
                  <p class="item-detail">{{ selectedResume.screening_result.overall_reason || '无总体评价' }}</p>
                </div>
              </div>
            </el-card>
          </div>
        </div>
        <el-empty v-else description="请选择简历查看详情" />
      </el-main>
    </el-container>

    <!-- 上传简历对话框 -->
    <el-dialog
      v-model="showUploadDialog"
      title="上传简历"
      width="500px"
      :close-on-click-modal="false"
      :close-on-press-escape="false"
    >
      <el-upload
        class="upload-area"
        drag
        :action="`${base.baseUrl}/resume/upload/`"
        name="file"
        :on-success="handleUploadSuccess"
        :on-error="handleUploadError"
        :before-upload="beforeUpload"
        accept=".pdf,.doc,.docx"
        :show-file-list="true"
        :limit="1"
      >
        <el-icon class="el-icon--upload"><upload-filled /></el-icon>
        <div class="el-upload__text">
          拖拽文件到此处或 <em>点击上传</em>
        </div>
        <template #tip>
          <div class="el-upload__tip">
            支持 PDF、Word 格式的简历文件，大小不超过 16MB
          </div>
        </template>
      </el-upload>
      <div class="dialog-footer">
        <el-button @click="showUploadDialog = false">取消</el-button>
      </div>
    </el-dialog>

    <!-- 复用现有的初筛对话框组件 -->
    <screening-dialog
      v-model:visible="showScreeningDialog"
      @confirm="handleScreeningConfirm"
      @cancel="handleScreeningCancel"
    />
  </el-container>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Plus, Search, UploadFilled } from '@element-plus/icons-vue'
import { formatDate } from '@/utils/format'
import api from '@/api'
import base from '@/api/base'
import ScreeningDialog from '@/components/ScreeningDialog.vue'

// 状态管理
const searchQuery = ref('')
const statusFilter = ref('')
const selectedResumeId = ref(null)
const showUploadDialog = ref(false)
const showScreeningDialog = ref(false)
const resumes = ref([])
const activeTab = ref('pending')

// 上传状态管理
const uploadStatus = ref({
  uploading: false,
  progress: 0
})

// 计算属性：过滤后的简历列表
const filteredResumes = computed(() => {
  let result = resumes.value
  
  // 状态筛选
  if (statusFilter.value) {
    result = result.filter(resume => resume.status === statusFilter.value)
  }
  
  // 搜索筛选
  if (searchQuery.value) {
    const query = searchQuery.value.toLowerCase()
    result = result.filter(resume => 
      resume.name.toLowerCase().includes(query)
    )
  }
  
  return result
})

// 计算属性：当前选中的简历
const selectedResume = computed(() => 
  resumes.value.find(r => r.id === selectedResumeId.value)
)

// 计算属性：按状态分类的简历列表
const pendingResumes = computed(() => 
  filteredResumes.value.filter(resume => resume.status === 'pending')
)

const passedResumes = computed(() => 
  filteredResumes.value.filter(resume => resume.status === 'passed')
)

const failedResumes = computed(() => 
  filteredResumes.value.filter(resume => resume.status === 'failed')
)

// 获取状态类型
const getStatusType = (status) => {
  switch (status) {
    case 'passed': return 'success'
    case 'failed': return 'danger'
    default: return 'info'
  }
}

// 获取状态文本
const getStatusText = (status) => {
  switch (status) {
    case 'passed': return '已通过'
    case 'failed': return '未通过'
    default: return '待初筛'
  }
}

// 事件处理方法
const handleResumeSelect = (resume) => {
  selectedResumeId.value = resume.id
}

// 处理上传进度
const handleProgress = (event) => {
  uploadStatus.value.uploading = true
  uploadStatus.value.progress = Math.round(event.percent)
}

// 处理上传成功
const handleUploadSuccess = (response) => {
  if (response.status === 200) {
    ElMessage.success(response.message)
    showUploadDialog.value = false
    // 重新获取简历列表
    fetchResumeList()
  } else {
    ElMessage.error(response.msg || '上传失败')
  }
}

// 处理上传取消
const handleUploadCancel = () => {
  uploadStatus.value = {
    uploading: false,
    progress: 0
  }
  showUploadDialog.value = false
}

const handleUploadError = (error) => {
  console.error('上传失败:', error)
  ElMessage.error('简历上传失败，请重试')
}

const beforeUpload = (file) => {
  const isValidType = ['application/pdf', 'application/msword', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'].includes(file.type)
  const isLt16M = file.size / 1024 / 1024 < 16

  if (!isValidType) {
    ElMessage.error('只能上传PDF或Word文件!')
    return false
  }
  if (!isLt16M) {
    ElMessage.error('文件大小不能超过 16MB!')
    return false
  }
  return true
}

const handleScreen = () => {
  if (!selectedResume.value) return
  showScreeningDialog.value = true
}

const handleRescreen = () => {
  if (!selectedResume.value) return
  showScreeningDialog.value = true
}

const handleScreeningConfirm = async (requirements) => {
  try {
    ElMessage.info('正在进行初筛分析...')
    const response = await api.screenResume(selectedResumeId.value, requirements)
    
    if (response.data.status === 200) {
      const screeningResult = response.data.data
      
      // 保存初筛结果到数据库
      try {
        const saveResponse = await api.saveScreeningResult(selectedResumeId.value, screeningResult)
        
        if (saveResponse.data.status === 200) {
          // 更新当前选中简历的状态和筛选结果
          const currentResume = resumes.value.find(r => r.id === selectedResumeId.value)
          if (currentResume) {
            currentResume.status = screeningResult.passed ? 'passed' : 'failed'
            currentResume.screening_time = saveResponse.data.data.screening_time
            currentResume.screening_result = screeningResult
          }
          
          if (screeningResult.passed) {
            ElMessage.success('初筛通过')
            // 自动切换到已通过标签页
            activeTab.value = 'passed'
          } else {
            ElMessage.warning(`初筛未通过：${screeningResult.overall_reason || '不符合要求'}`)
            // 自动切换到未通过标签页
            activeTab.value = 'failed'
          }
        } else {
          ElMessage.error(saveResponse.data.msg || '初筛结果保存失败')
        }
      } catch (saveError) {
        console.error('保存初筛结果失败:', saveError)
        ElMessage.error('初筛结果保存失败，请重试')
        return
      }
    } else {
      ElMessage.error(response.data.msg || '初筛失败')
    }
  } catch (error) {
    console.error('初筛失败:', error)
    ElMessage.error(error.response?.data?.msg || '初筛过程出错')
  } finally {
    showScreeningDialog.value = false
  }
}

const handleScreeningCancel = () => {
  showScreeningDialog.value = false
}

// 获取简历列表
const fetchResumeList = async () => {
  try {
    const response = await api.getResumeList()
    if (response.data.status === 200) {
      resumes.value = response.data.data
    } else {
      ElMessage.error('获取简历列表失败')
    }
  } catch (error) {
    console.error('获取简历列表失败:', error)
    ElMessage.error('获取简历列表失败，请重试')
  }
}

// 组件挂载时获取简历列表
onMounted(() => {
  fetchResumeList()
})
</script>

<style scoped>
.screening-container {
  height: 100vh;
  background-color: #f5f7fa;
}

.screening-header {
  background-color: #fff;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 20px;
}

.main-container {
  height: calc(100vh - 60px);
}

.screening-aside {
  background-color: #fff;
  border-right: 1px solid #e6e6e6;
}

.aside-header {
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.resume-list {
  height: calc(100% - 120px);
  padding: 0 20px;
}

.resume-item {
  margin-bottom: 16px;
  cursor: pointer;
  transition: all 0.3s;
}

.resume-item.active .el-card {
  border-color: var(--el-color-primary);
}

.resume-card-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.resume-info h3 {
  margin: 0 0 8px;
  font-size: 16px;
  color: #303133;
}

.resume-date {
  font-size: 12px;
  color: #909399;
}

.screening-main {
  padding: 20px;
  background-color: #f5f7fa;
}

.screening-content {
  background-color: #fff;
  border-radius: 4px;
  padding: 20px;
}

.resume-detail {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.resume-header {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.resume-meta {
  display: flex;
  align-items: center;
  gap: 12px;
}

.upload-time {
  color: #909399;
  font-size: 14px;
}

.status-tag {
  font-weight: bold;
}

.action-buttons {
  display: flex;
  gap: 12px;
}

.screening-result {
  margin-top: 20px;
}

.result-card {
  margin-bottom: 20px;
}

.result-content {
  padding: 20px;
}

.result-item {
  margin-bottom: 20px;
  padding-bottom: 15px;
  border-bottom: 1px solid #ebeef5;
}

.result-item:last-child {
  border-bottom: none;
  margin-bottom: 0;
  padding-bottom: 0;
}

.item-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}

.item-title {
  font-weight: bold;
  color: #303133;
}

.item-detail {
  margin: 8px 0 0;
  color: #606266;
  line-height: 1.5;
}

.custom-requirements-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.custom-requirement-item {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.upload-area {
  width: 100%;
}

.upload-content {
  padding: 20px;
}

.upload-progress {
  margin-top: 20px;
}

.dialog-footer {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  padding-top: 20px;
}
</style> 
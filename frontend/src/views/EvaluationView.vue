<template>
  <el-container class="evaluation-container">
    <!-- 顶部导航 -->
    <el-header class="evaluation-header">
      <div class="header-left">
        <h1 class="app-title">简历评估</h1>
      </div>
    </el-header>

    <el-container class="main-container">
      <!-- 左侧简历列表 -->
      <el-aside width="280px" class="evaluation-aside">
        <div class="aside-header">
          <el-input
            v-model="searchQuery"
            placeholder="搜索简历..."
            prefix-icon="Search"
            clearable
          />
        </div>

        <div class="resume-list">
          <el-scrollbar>
            <div
              v-for="resume in filteredResumes"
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
                  <el-tag size="small" type="success">初筛通过</el-tag>
                </div>
              </el-card>
            </div>
          </el-scrollbar>
        </div>
      </el-aside>

      <!-- 中间职位模板区域 -->
      <el-main class="position-main">
        <div class="position-header">
          <h2>职位模板</h2>
          <el-button type="primary" @click="showTemplateDialog = true">
            <el-icon><Plus /></el-icon>添加模板
          </el-button>
        </div>

        <div class="position-list">
          <el-table :data="positionTemplates" style="width: 100%">
            <el-table-column prop="name" label="职位名称" />
            <el-table-column prop="type" label="职位类型">
              <template #default="scope">
                {{ getPositionType(scope.row.type) }}
              </template>
            </el-table-column>
            <el-table-column prop="education" label="学历要求">
              <template #default="scope">
                {{ getEducationText(scope.row.education) }}
              </template>
            </el-table-column>
            <el-table-column label="技能要求">
              <template #default="scope">
                <el-tag
                  v-for="skill in scope.row.skills"
                  :key="skill.id"
                  size="small"
                  :type="getSkillLevelType(skill.level)"
                  class="skill-tag"
                >
                  {{ skill.name }} ({{ getSkillLevelText(skill.level) }})
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="180">
              <template #default="scope">
                <el-button
                  type="primary"
                  size="small"
                  @click="handleTemplateSelect(scope.row)"
                >
                  选择
                </el-button>
                <el-button
                  type="danger"
                  size="small"
                  @click="handleDeleteTemplate(scope.row)"
                >
                  删除
                </el-button>
              </template>
            </el-table-column>
          </el-table>
        </div>
      </el-main>

      <!-- 右侧评估区域 -->
      <el-aside width="400px" class="evaluation-form-aside" v-if="selectedResumeId && selectedTemplate">
        <div class="evaluation-form-header">
          <h2>评估表单</h2>
        </div>
        <div class="evaluation-form-content">
          <el-form :model="evaluationForm" label-width="100px">
            <div class="skills-evaluation">
              <h3>技能评估</h3>
              <el-form-item 
                v-for="skill in getTemplateSkills(selectedTemplate)"
                :key="skill.id"
                :label="skill.name"
              >
                <el-rate
                  v-model="evaluationForm.skills[skill.id]"
                  :max="3"
                  show-score
                  :texts="['不符合', '基本符合', '完全符合']"
                />
                <el-input
                  v-model="evaluationForm.skillComments[skill.id]"
                  type="textarea"
                  :rows="2"
                  placeholder="评价说明"
                />
              </el-form-item>
            </div>

            <div class="overall-evaluation">
              <h3>综合评估</h3>
              <el-form-item label="匹配程度">
                <el-rate
                  v-model="evaluationForm.overallMatch"
                  :max="5"
                  show-score
                />
              </el-form-item>
              <el-form-item label="评估意见">
                <el-input
                  v-model="evaluationForm.overallComment"
                  type="textarea"
                  :rows="4"
                  placeholder="请输入综合评估意见"
                />
              </el-form-item>
            </div>

            <div class="form-actions">
              <el-button type="primary" @click="handleSubmitEvaluation">提交评估</el-button>
              <el-button @click="resetEvaluationForm">重置</el-button>
            </div>
          </el-form>
        </div>
      </el-aside>
    </el-container>

    <!-- 添加职位模板对话框 -->
    <el-dialog
      v-model="showTemplateDialog"
      title="添加职位"
      width="50%"
      class="template-dialog"
    >
      <el-form
        ref="templateFormRef"
        :model="templateForm"
        :rules="templateRules"
        label-width="100px"
        class="template-form"
      >
        <el-form-item label="职位名称" prop="name">
          <el-input v-model="templateForm.name" placeholder="请输入职位名称" />
        </el-form-item>
        
        <el-form-item label="职位类型" prop="type">
          <el-select v-model="templateForm.type" placeholder="请选择职位类型" class="full-width">
            <el-option label="全职" value="full-time" />
            <el-option label="兼职" value="part-time" />
            <el-option label="实习" value="internship" />
          </el-select>
        </el-form-item>
        
        <el-form-item label="学历要求" prop="education">
          <el-select v-model="templateForm.education" placeholder="请选择学历要求" class="full-width">
            <el-option label="不限" value="none" />
            <el-option label="大专" value="college" />
            <el-option label="本科" value="bachelor" />
            <el-option label="硕士" value="master" />
            <el-option label="博士" value="phd" />
          </el-select>
        </el-form-item>
        
        <el-form-item label="职位描述" prop="description">
          <el-input
            v-model="templateForm.description"
            type="textarea"
            rows="4"
            placeholder="请输入职位描述"
            class="description-input"
          />
        </el-form-item>
        
        <!-- 技能要求部分 -->
        <el-form-item label="技能要求" class="skills-form-item">
          <div class="skills-container">
            <div
              v-for="(skill, index) in templateForm.skills"
              :key="index"
              class="skill-item"
            >
              <div class="skill-content">
                <el-input
                  v-model="skill.name"
                  placeholder="技能名称"
                  class="skill-name"
                />
                <el-select
                  v-model="skill.level"
                  placeholder="熟练度"
                  class="skill-level"
                >
                  <el-option label="了解" :value="1" />
                  <el-option label="熟悉" :value="2" />
                  <el-option label="精通" :value="3" />
                </el-select>
                <el-checkbox v-model="skill.required" class="skill-required">必需</el-checkbox>
                <el-button
                  type="danger"
                  :icon="Delete"
                  circle
                  class="delete-skill-btn"
                  @click="removeSkill(index)"
                />
              </div>
            </div>
            <el-button type="primary" class="add-skill-btn" @click="addSkill">
              <el-icon><Plus /></el-icon>添加技能
            </el-button>
          </div>
        </el-form-item>
      </el-form>
      
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="showTemplateDialog = false">取消</el-button>
          <el-button type="primary" @click="handleTemplateSubmit">确定</el-button>
        </span>
      </template>
    </el-dialog>
  </el-container>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Plus, Search, Delete } from '@element-plus/icons-vue'
import { formatDate } from '@/utils/format'
import api from '@/api'

// 状态管理
const searchQuery = ref('')
const selectedResumeId = ref(null)
const selectedTemplate = ref(null)
const showTemplateDialog = ref(false)
const resumes = ref([])
const positionTemplates = ref([])
const templateFormRef = ref(null)

// 模板表单数据
const templateForm = ref({
  name: '',
  type: '',
  education: '',
  description: '',
  skills: []
})

// 模板表单验证规则
const templateRules = {
  name: [
    { required: true, message: '请输入职位名称', trigger: 'blur' },
    { min: 2, max: 50, message: '长度在 2 到 50 个字符', trigger: 'blur' }
  ],
  type: [
    { required: true, message: '请选择职位类型', trigger: 'change' }
  ],
  education: [
    { required: true, message: '请选择学历要求', trigger: 'change' }
  ]
}

// 评估表单数据
const evaluationForm = ref({
  skills: {},
  skillComments: {},
  overallMatch: 0,
  overallComment: ''
})

// 计算属性：过滤后的简历列表
const filteredResumes = computed(() => {
  let result = resumes.value
  
  if (searchQuery.value) {
    const query = searchQuery.value.toLowerCase()
    result = result.filter(resume => 
      resume.name.toLowerCase().includes(query)
    )
  }
  
  return result.filter(resume => resume.status === 'passed')
})

// 获取职位类型文本
const getPositionType = (type) => {
  const types = {
    'full-time': '全职',
    'part-time': '兼职',
    'intern': '实习'
  }
  return types[type] || type
}

// 获取学历要求文本
const getEducationText = (education) => {
  const educations = {
    'college': '大专',
    'bachelor': '本科',
    'master': '硕士',
    'phd': '博士'
  }
  return educations[education] || education
}

// 获取技能等级文本
const getSkillLevelText = (level) => {
  const levels = {
    1: '了解',
    2: '熟练',
    3: '精通'
  }
  return levels[level] || level
}

// 获取技能等级标签类型
const getSkillLevelType = (level) => {
  const types = {
    1: 'info',
    2: 'success',
    3: 'warning'
  }
  return types[level] || 'info'
}

// 获取模板技能
const getTemplateSkills = (templateId) => {
  const template = positionTemplates.value.find(t => t.id === templateId)
  return template ? template.skills : []
}

// 事件处理方法
const handleResumeSelect = (resume) => {
  selectedResumeId.value = resume.id
  resetEvaluationForm()
}

const handleTemplateSelect = (template) => {
  selectedTemplate.value = template.id
  resetEvaluationForm()
}

// 添加技能
const addSkill = () => {
  templateForm.value.skills.push({
    name: '',
    level: '',
    required: true
  })
}

// 移除技能
const removeSkill = (index) => {
  templateForm.value.skills.splice(index, 1)
}

// 获取简历列表
const fetchResumeList = async () => {
  try {
    const response = await api.getResumeList()
    if (response.data.status === 200 || response.data.code === 200) {
      resumes.value = response.data.data
    } else {
      ElMessage.error(response.data.msg || response.data.message || '获取简历列表失败')
    }
  } catch (error) {
    console.error('获取简历列表失败:', error)
    ElMessage.error(error.response?.data?.msg || error.response?.data?.message || '获取简历列表失败，请重试')
  }
}

// 获取职位模板列表
const fetchPositionTemplates = async () => {
  try {
    const response = await api.getPositions()
    if (response.data.status === 200 || response.data.code === 200) {
      positionTemplates.value = response.data.data
    } else {
      ElMessage.error(response.data.msg || response.data.message || '获取职位模板列表失败')
    }
  } catch (error) {
    console.error('获取职位模板列表失败:', error)
    ElMessage.error(error.response?.data?.msg || error.response?.data?.message || '获取职位模板列表失败，请重试')
  }
}

// 处理模板提交
const handleTemplateSubmit = async () => {
  try {
    await templateFormRef.value.validate()
    
    // 构造符合后端模型的数据结构
    const positionData = {
      name: templateForm.value.name,
      type: templateForm.value.type,
      education: templateForm.value.education,
      description: templateForm.value.description || '',
      status: 'active',
      skills: templateForm.value.skills
        .filter(skill => skill.name && skill.level) // 过滤掉未填写完整的技能
        .map(skill => ({
          name: skill.name.trim(),
          level: parseInt(skill.level),
          required: !!skill.required
      }))
    }
    
    // 验证必填字段
    if (!positionData.name || !positionData.type || !positionData.education) {
      ElMessage.error('请填写所有必填字段')
      return
    }
    
    // 验证至少添加一个技能
    if (positionData.skills.length === 0) {
      ElMessage.error('请至少添加一个技能要求')
      return
    }

    // 打印请求数据，用于调试
    console.log('创建职位请求数据:', positionData)
    
    const response = await api.createPosition(positionData)
    console.log('创建职位响应:', response) // 添加响应日志

    if (response.data.status === 200 || response.data.code === 200) {
      ElMessage.success('职位创建成功')
      showTemplateDialog.value = false
      // 重新获取模板列表
      await fetchPositionTemplates()
      // 重置表单
      resetTemplateForm()
    } else {
      const errorMsg = response.data.msg || response.data.message || '创建失败'
      console.error('创建职位失败:', errorMsg)
      ElMessage.error(errorMsg)
    }
  } catch (error) {
    console.error('创建职位失败:', error)
    // 更详细的错误信息处理
    if (error.response) {
      // 服务器响应了错误状态码
      const errorMsg = error.response.data.msg || error.response.data.message || '服务器响应错误'
      console.error('服务器响应:', error.response)
      ElMessage.error(`创建失败: ${errorMsg}`)
    } else if (error.request) {
      // 请求发送了但没有收到响应
      console.error('没有收到响应:', error.request)
      ElMessage.error('创建失败: 服务器无响应')
    } else {
      // 请求配置出错
      console.error('请求配置错误:', error.message)
      ElMessage.error(`创建失败: ${error.message}`)
    }
  }
}

// 重置职位表单
const resetTemplateForm = () => {
  templateForm.value = {
    name: '',
    type: '',
    education: '',
    description: '',
    skills: []
  }
}

// 提交评估
const handleSubmitEvaluation = async () => {
  if (!selectedTemplate.value || !selectedResumeId.value) {
    ElMessage.warning('请选择简历和职位模板')
    return
  }

  try {
    // TODO: 实现评估提交逻辑
    ElMessage.success('评估提交成功')
    resetEvaluationForm()
  } catch (error) {
    console.error('提交评估失败:', error)
    ElMessage.error('提交评估失败，请重试')
  }
}

// 重置评估表单
const resetEvaluationForm = () => {
  evaluationForm.value = {
    skills: {},
    skillComments: {},
    overallMatch: 0,
    overallComment: ''
  }
}

// 添加删除模板方法
const handleDeleteTemplate = async (template) => {
  try {
    // TODO: 实现删除模板的API调用
    ElMessage.success('模板删除成功')
    await fetchPositionTemplates()
  } catch (error) {
    console.error('删除模板失败:', error)
    ElMessage.error('删除模板失败，请重试')
  }
}

// 组件挂载时获取数据
onMounted(() => {
  fetchResumeList()
  fetchPositionTemplates()
})
</script>

<style scoped>
.evaluation-container {
  height: 100vh;
  background-color: #f5f7fa;
}

.evaluation-header {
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

.evaluation-aside {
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
  height: calc(100% - 80px);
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

.position-main {
  padding: 20px;
  background-color: #f5f7fa;
}

.position-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.position-header h2 {
  margin: 0;
}

.position-card {
  margin-bottom: 20px;
  cursor: pointer;
  transition: all 0.3s;
}

.position-card.active {
  border-color: var(--el-color-primary);
}

.position-card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.position-card-header h3 {
  margin: 0;
  font-size: 16px;
}

.position-card-content {
  font-size: 14px;
}

.skills-list {
  margin: 10px 0;
}

.skill-tag {
  margin: 4px;
}

.description {
  color: #606266;
  margin-top: 10px;
  font-size: 13px;
}

.evaluation-form-aside {
  background-color: #fff;
  border-left: 1px solid #e6e6e6;
  padding: 20px;
}

.evaluation-form-header {
  margin-bottom: 20px;
}

.evaluation-form-header h2 {
  margin: 0;
}

.skills-evaluation,
.overall-evaluation {
  margin-bottom: 20px;
  padding: 20px;
  background-color: #f8f9fa;
  border-radius: 4px;
}

.skills-evaluation h3,
.overall-evaluation h3 {
  margin-top: 0;
  margin-bottom: 16px;
  color: #303133;
}

.skill-item {
  display: flex;
  gap: 10px;
  margin-bottom: 10px;
}

.skill-name {
  flex: 1;
}

.form-actions {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
  gap: 12px;
}

.skills-container {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.skill-item {
  display: flex;
  align-items: center;
  gap: 12px;
}

.skill-name {
  flex: 2;
}

.skill-level {
  flex: 1;
}

/* 添加新的样式 */
.template-dialog :deep(.el-dialog__body) {
  padding: 30px;
}

.template-form {
  max-width: 100%;
}

.full-width {
  width: 100%;
}

.description-input {
  font-family: inherit;
}

.skills-form-item {
  margin-bottom: 0;
}

.skills-container {
  display: flex;
  flex-direction: column;
  gap: 16px;
  padding: 20px;
  background-color: var(--el-fill-color-light);
  border-radius: 8px;
}

.skill-item {
  background-color: white;
  border-radius: 8px;
  padding: 16px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
  transition: all 0.3s ease;
}

.skill-item:hover {
  box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);
}

.skill-content {
  display: flex;
  align-items: center;
  gap: 12px;
}

.skill-name {
  flex: 2;
}

.skill-level {
  flex: 1;
  min-width: 120px;
}

.skill-required {
  margin: 0 12px;
}

.delete-skill-btn {
  padding: 8px;
  transition: all 0.3s ease;
}

.delete-skill-btn:hover {
  background-color: var(--el-color-danger-light-3);
  transform: scale(1.05);
}

.add-skill-btn {
  align-self: flex-start;
  margin-top: 8px;
}

.dialog-footer {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  padding-top: 20px;
}

/* 覆盖 Element Plus 默认样式 */
:deep(.el-form-item__label) {
  font-weight: 500;
}

:deep(.el-input__wrapper),
:deep(.el-select__wrapper) {
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
}

:deep(.el-input__wrapper:hover),
:deep(.el-select__wrapper:hover) {
  box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);
}
</style> 
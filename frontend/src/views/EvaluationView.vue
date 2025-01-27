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
          <el-row :gutter="20">
            <el-col :span="12" v-for="template in positionTemplates" :key="template.id">
              <el-card 
                class="position-card"
                :class="{ active: selectedTemplate === template.id }"
                @click="handleTemplateSelect(template)"
              >
                <template #header>
                  <div class="position-card-header">
                    <h3>{{ template.name }}</h3>
                    <el-tag size="small">{{ getPositionType(template.type) }}</el-tag>
                  </div>
                </template>
                <div class="position-card-content">
                  <p><strong>学历要求：</strong>{{ getEducationText(template.education) }}</p>
                  <div class="skills-list">
                    <strong>技能要求：</strong>
                    <el-tag 
                      v-for="skill in template.skills" 
                      :key="skill.id"
                      size="small"
                      :type="getSkillLevelType(skill.level)"
                      class="skill-tag"
                    >
                      {{ skill.name }} ({{ getSkillLevelText(skill.level) }})
                    </el-tag>
                  </div>
                  <p class="description" v-if="template.description">{{ template.description }}</p>
                </div>
              </el-card>
            </el-col>
          </el-row>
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
      title="添加职位模板"
      width="600px"
      :close-on-click-modal="false"
    >
      <el-form :model="templateForm" label-width="100px" :rules="templateRules" ref="templateFormRef">
        <el-form-item label="职位名称" prop="name">
          <el-input v-model="templateForm.name" placeholder="请输入职位名称" />
        </el-form-item>
        
        <el-form-item label="职位类型" prop="type">
          <el-select v-model="templateForm.type" placeholder="请选择职位类型">
            <el-option label="全职" value="full-time" />
            <el-option label="兼职" value="part-time" />
            <el-option label="实习" value="intern" />
          </el-select>
        </el-form-item>

        <el-form-item label="学历要求" prop="education">
          <el-select v-model="templateForm.education" placeholder="请选择最低学历要求">
            <el-option label="大专" value="college" />
            <el-option label="本科" value="bachelor" />
            <el-option label="硕士" value="master" />
            <el-option label="博士" value="phd" />
          </el-select>
        </el-form-item>

        <el-form-item label="职位要求" prop="description">
          <el-input
            v-model="templateForm.description"
            type="textarea"
            :rows="4"
            placeholder="请输入职位要求（选填）"
          />
        </el-form-item>

        <el-form-item label="技能要求" prop="skills">
          <div v-for="(skill, index) in templateForm.skills" :key="index" class="skill-item">
            <el-input v-model="skill.name" placeholder="技能名称" class="skill-name" />
            <el-select v-model="skill.level" placeholder="要求等级" class="skill-level">
              <el-option :label="getSkillLevelText(1)" :value="1" />
              <el-option :label="getSkillLevelText(2)" :value="2" />
              <el-option :label="getSkillLevelText(3)" :value="3" />
            </el-select>
            <el-button type="danger" @click="removeSkill(index)" :icon="Delete">删除</el-button>
          </div>
          <el-button type="primary" @click="addSkill" :icon="Plus">添加技能要求</el-button>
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
  name: '',           // 职位名称
  type: '',          // 职位类型：full-time, part-time, intern
  education: '',     // 学历要求：college, bachelor, master, phd
  description: '',   // 职位要求（选填）
  status: 'active',  // 状态：active, closed
  skills: []         // 关联技能需求
})

// 模板表单验证规则
const templateRules = {
  name: [{ required: true, message: '请输入职位名称', trigger: 'blur' }],
  type: [{ required: true, message: '请选择职位类型', trigger: 'change' }],
  education: [{ required: true, message: '请选择学历要求', trigger: 'change' }],
  skills: [{ required: true, message: '请添加至少一项技能要求', trigger: 'change' }]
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
    level: 1
  })
}

// 删除技能
const removeSkill = (index) => {
  templateForm.value.skills.splice(index, 1)
}

// 提交模板
const handleTemplateSubmit = async () => {
  if (!templateFormRef.value) return
  
  try {
    await templateFormRef.value.validate()
    
    // 构造符合后端模型的数据结构
    const positionData = {
      name: templateForm.value.name,
      type: templateForm.value.type,
      education: templateForm.value.education,
      description: templateForm.value.description,
      status: 'active',
      skills: templateForm.value.skills.map(skill => ({
        name: skill.name,
        level: skill.level
      }))
    }
    
    const response = await api.createPosition(positionData)
    if (response.data.status === 200) {
      ElMessage.success('职位创建成功')
      showTemplateDialog.value = false
      // 重新获取模板列表
      fetchPositionTemplates()
      // 重置表单
      templateForm.value = {
        name: '',
        type: '',
        education: '',
        description: '',
        status: 'active',
        skills: []
      }
    } else {
      ElMessage.error(response.data.message)
    }
  } catch (error) {
    console.error('创建职位失败:', error)
    ElMessage.error('创建职位失败，请重试')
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

// 获取职位模板列表
const fetchPositionTemplates = async () => {
  try {
    const response = await api.getPositions()
    if (response.data.status === 200) {
      positionTemplates.value = response.data.data
    } else {
      ElMessage.error('获取职位模板列表失败')
    }
  } catch (error) {
    console.error('获取职位模板列表失败:', error)
    ElMessage.error('获取职位模板列表失败，请重试')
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
</style> 
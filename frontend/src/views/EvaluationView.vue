<template>
  <el-container class="evaluation-container">
    <!-- 顶部导航 -->
    <el-header class="evaluation-header">
      <div class="header-left">
        <h1 class="app-title">简历评估</h1>
      </div>
      <div class="header-right">
        <el-button type="primary" @click="navigateToSchedule">
          <el-icon><Calendar /></el-icon>日程管理
        </el-button>
      </div>
    </el-header>

    <!-- 步骤指引 -->
    <div class="steps-guide">
      <el-steps :active="currentStep" finish-status="success" simple>
        <el-step title="选择简历" />
        <el-step title="选择职位模板" />
        <el-step title="查看评估结果" />
      </el-steps>
    </div>

    <el-container class="main-container">
      <!-- 左侧简历列表 -->
      <el-aside width="280px" class="evaluation-aside">
        <div class="aside-header">
          <h3 class="section-title">
            <span class="step-number">1</span> 选择初筛通过的简历
          </h3>
          <el-input
            v-model="searchQuery"
            placeholder="搜索简历..."
            prefix-icon="Search"
            clearable
          />
        </div>

        <div class="resume-list">
          <el-scrollbar :view-style="{ height: '100%' }">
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
            <div v-if="filteredResumes.length === 0" class="empty-list">
              <el-empty description="暂无初筛通过的简历" />
            </div>
          </el-scrollbar>
        </div>
      </el-aside>

      <!-- 主内容区域 -->
      <el-main class="app-main">
        <template v-if="selectedResumeId">
          <div class="main-content">
            <el-tabs v-model="activeTab" v-if="selectedResumeId" @tab-change="handleTabChange">
              <!-- 职位模板选择标签页 -->
              <el-tab-pane label="选择职位模板" name="template">
                <div class="position-header">
                  <h3 class="section-title">
                    <span class="step-number">2</span> 选择职位模板
                  </h3>
                  <el-button type="primary" @click="showTemplateDialog = true">
                    <el-icon><Plus /></el-icon>添加模板
                  </el-button>
                </div>

                <div class="position-list">
                  <el-table 
                    :data="positionTemplates" 
                    style="width: 100%"
                    highlight-current-row
                    @row-click="handleTemplateRowClick"
                    :row-class-name="getRowClassName"
                  >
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
                          @click.stop="handleTemplateSelect(scope.row)"
                          :disabled="!selectedResumeId.value"
                        >
                          {{ selectedTemplate === scope.row.id ? '已选择' : '选择' }}
                        </el-button>
                        <el-button
                          type="danger"
                          size="small"
                          @click.stop="handleDeleteTemplate(scope.row)"
                        >
                          删除
                        </el-button>
                      </template>
                    </el-table-column>
                  </el-table>
                </div>

                <!-- 未选择简历时的提示 -->
                <div v-if="!selectedResumeId" class="template-hint">
                  <el-alert
                    title="请先选择一份简历"
                    type="info"
                    :closable="false"
                    show-icon
                  />
                </div>
              </el-tab-pane>

              <!-- 评估结果标签页 -->
              <el-tab-pane label="评估结果" name="evaluation" v-if="showEvaluationTab">
                <div class="evaluation-content">
                  <div class="evaluation-header">
                    <h2>{{ getSelectedResumeName() }} - 评估报告</h2>
                    <div class="header-actions">
                      <el-button type="success">
                        <el-icon><Download /></el-icon>导出报告
                      </el-button>
                      <el-button type="primary" @click="resetEvaluation">
                        <el-icon><RefreshRight /></el-icon>重新评估
                      </el-button>
                    </div>
                  </div>

                  <!-- 评分和匹配度 -->
                  <el-row :gutter="20">
                    <el-col :span="12">
                      <el-card class="score-card">
                        <template #header>
                          <div class="card-header">
                            <span>总体匹配度</span>
                            <el-tooltip content="基于简历完整度、技能匹配度、工作经验等多维度评分">
                              <el-icon><QuestionFilled /></el-icon>
                            </el-tooltip>
                          </div>
                        </template>
                        <div class="score-content">
                          <el-progress
                            type="dashboard"
                            :percentage="evaluationResult?.overall_match_score || 0"
                            :color="getMatchScoreColor(evaluationResult?.overall_match_score || 0)"
                          />
                          <div class="score-detail">
                            {{ evaluationResult?.overall_match_score || 0 }}%
                            <el-tag :type="getScoreType(evaluationResult?.overall_match_score || 0)" class="score-tag">
                              {{ getMatchScoreLabel(evaluationResult?.overall_match_score || 0) }}
                            </el-tag>
                          </div>
                        </div>
                      </el-card>
                    </el-col>

                    <el-col :span="12">
                      <el-card class="education-card">
                        <template #header>
                          <div class="card-header">
                            <span>教育背景评估</span>
                          </div>
                        </template>
                        <div class="education-content">
                          <div class="education-match">
                            <h4>学历要求匹配</h4>
                            <el-tag 
                              :type="evaluationResult?.education_match?.matched ? 'success' : 'danger'"
                              size="large"
                            >
                              {{ evaluationResult?.education_match?.matched ? '符合要求' : '不符合要求' }}
                            </el-tag>
                            <div class="match-comments">
                              {{ evaluationResult?.education_match?.comments || '' }}
                            </div>
                          </div>
                        </div>
                      </el-card>
                    </el-col>
                  </el-row>

                  <!-- 技能评估 -->
                  <el-card class="skills-card">
                    <template #header>
                      <div class="card-header">
                        <span>技能评估</span>
                      </div>
                    </template>
                    <div class="skills-content">
                      <div v-for="(skill, index) in evaluationResult?.skills_evaluation || []" 
                           :key="index" 
                           class="skill-item">
                        <div class="skill-header">
                          <span class="skill-name">{{ skill.skill_name }}</span>
                          <el-rate 
                            v-model="skill.score" 
                            disabled 
                            show-score
                            :max="5"
                          />
                        </div>
                        <div class="skill-detail">
                          <p><strong>期望水平：</strong>{{ skill.expected_level }}</p>
                          <p><strong>实际水平：</strong>{{ skill.actual_level }}</p>
                          <p class="skill-comments"><strong>评价：</strong>{{ skill.comments }}</p>
                        </div>
                      </div>
                    </div>
                  </el-card>

                  <!-- AI 评估建议 -->
                  <el-card class="suggestion-card">
                    <template #header>
                      <div class="card-header">
                        <span>AI 评估建议</span>
                        <el-tag type="info" effect="plain">基于大模型分析</el-tag>
                      </div>
                    </template>
                    <div class="suggestion-content">
                      <div class="strength-weakness">
                        <div class="strengths">
                          <h4>
                            <el-icon><CircleCheckFilled /></el-icon>
                            优势亮点
                          </h4>
                          <ul>
                            <li v-for="(strength, index) in evaluationResult?.strengths || []"
                                :key="index">
                              {{ strength }}
                            </li>
                          </ul>
                        </div>
                        <div class="weaknesses">
                          <h4>
                            <el-icon><WarningFilled /></el-icon>
                            需要改进
                          </h4>
                          <ul>
                            <li v-for="(weakness, index) in evaluationResult?.weaknesses || []"
                                :key="index">
                              {{ weakness }}
                            </li>
                          </ul>
                        </div>
                      </div>
                      <div class="overall-comments">
                        <h4>整体评价</h4>
                        <p>{{ evaluationResult?.overall_comments || '' }}</p>
                      </div>
                      <div class="interview-suggestions">
                        <h4>面试建议</h4>
                        <ul>
                          <li v-for="(suggestion, index) in evaluationResult?.interview_suggestions || []"
                              :key="index">
                            {{ suggestion }}
                          </li>
                        </ul>
                      </div>
                    </div>
                  </el-card>

                  <!-- 在评估结果展示区域添加保存按钮 -->
                  <div class="evaluation-actions">
                    <el-button 
                      type="primary" 
                      @click="handleEvaluationComplete(getCurrentEvaluation())"
                      :loading="saving">
                      保存评估结果
                    </el-button>
                  </div>
                </div>
              </el-tab-pane>
            </el-tabs>

            <!-- 底部操作提示栏 -->
            <div class="action-hint" v-if="shouldShowActionHint">
              <el-alert
                :title="actionHintTitle"
                :type="actionHintType"
                :closable="false"
                show-icon
              />
              <el-button 
                v-if="canStartEvaluation"
                type="primary" 
                size="large"
                @click="handleStartEvaluation" 
                :loading="evaluationLoading"
                class="start-evaluation-btn"
              >
                开始评估
              </el-button>
            </div>
          </div>
        </template>

        <!-- 未选择简历时的提示 -->
        <div v-else class="empty-evaluation">
          <el-empty description="请先选择一份初筛通过的简历">
            <template #image>
              <el-icon class="empty-icon"><Document /></el-icon>
            </template>
          </el-empty>
        </div>
      </el-main>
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
            <el-option label="实习" value="intern" />
          </el-select>
        </el-form-item>
        
        <!-- 修改学历要求选择器 -->
        <el-form-item label="学历要求" prop="education">
          <el-select v-model="templateForm.education" placeholder="请选择学历要求" class="full-width">
            <!-- 移除 "不限" 选项 -->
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
import { ref, computed, onMounted, watch, nextTick } from 'vue'
import { ElMessage, ElMessageBox, ElLoading } from 'element-plus'
import { Plus, Search, Delete, Document, Download, RefreshRight, QuestionFilled, CircleCheckFilled, WarningFilled, Calendar } from '@element-plus/icons-vue'
import { formatDate } from '@/utils/format'
import api from '@/api'
import { useRouter, useRoute } from 'vue-router'

const router = useRouter()
const route = useRoute()

// 获取路由参数
const resumeId = ref(route.query.resumeId)
const fromScreening = ref(route.query.fromScreening === 'true')

// 状态管理
const searchQuery = ref('')
const selectedResumeId = ref(null)
const selectedTemplate = ref(null)
const showTemplateDialog = ref(false)
const resumes = ref([])
const positionTemplates = ref([])
const templateFormRef = ref(null)
const evaluationResult = ref(null)
const evaluationLoading = ref(false)
const currentStep = ref(0)
const activeTab = ref('template')
// 添加评估历史记录
const evaluationHistory = ref(new Map())

// 添加显示评估标签页的计算属性
const showEvaluationTab = computed(() => {
  // 如果有评估结果，则显示评估标签页
  if (evaluationResult.value) {
    return true
  }
  
  // 如果没有评估结果，但有历史评估结果，也显示评估标签页
  if (selectedResumeId.value && selectedTemplate.value) {
    const historyKey = `${selectedResumeId.value}_${selectedTemplate.value}`
    return evaluationHistory.value.has(historyKey)
  }
  
  return false
})

// 模板表单数据
const templateForm = ref({
  name: '',
  type: '',
  education: 'bachelor', // 设置默认值为本科
  description: '',
  skills: []
})

// 修改模板表单验证规则
const templateRules = {
  name: [
    { required: true, message: '请输入职位名称', trigger: 'blur' },
    { min: 2, max: 50, message: '长度在 2 到 50 个字符', trigger: 'blur' }
  ],
  type: [
    { required: true, message: '请选择职位类型', trigger: 'change' }
  ],
  education: [
    { required: true, message: '请选择学历要求', trigger: 'change' },
    { 
      validator: (rule, value, callback) => {
        const validEducation = ['college', 'bachelor', 'master', 'phd']
        if (!validEducation.includes(value)) {
          callback(new Error('无效的学历要求'))
        } else {
          callback()
        }
      },
      trigger: 'change'
    }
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

// 获取选中的简历名称
const getSelectedResumeName = () => {
  if (!selectedResumeId.value) return ''
  const resume = resumes.value.find(r => r.id === selectedResumeId.value)
  return resume ? resume.name : ''
}

// 获取选中的职位模板名称
const getSelectedTemplateName = () => {
  if (!selectedTemplate.value) return ''
  const template = positionTemplates.value.find(t => t.id === selectedTemplate.value)
  return template ? template.name : ''
}

// 获取匹配分数颜色
const getMatchScoreColor = (score) => {
  if (score >= 80) return '#67C23A' // 绿色
  if (score >= 60) return '#E6A23C' // 黄色
  return '#F56C6C' // 红色
}

// 获取分数类型
const getScoreType = (score) => {
  if (score >= 80) return 'success'
  if (score >= 60) return 'warning'
  return 'danger'
}

// 获取匹配分数标签
const getMatchScoreLabel = (score) => {
  if (score >= 80) return '高度匹配'
  if (score >= 60) return '基本匹配'
  return '匹配度低'
}

// 添加防抖函数
const debounce = (fn, delay) => {
  let timer = null
  return function (...args) {
    if (timer) clearTimeout(timer)
    timer = setTimeout(() => {
      fn.apply(this, args)
    }, delay)
  }
}

// 修改事件处理方法
const handleResumeSelect = debounce(async (resume) => {
  // 显示选择反馈
  ElMessage.success(`已选择简历：${resume.name}`)
  
  // 更新选中状态
  selectedResumeId.value = resume.id
  
  // 检查是否有历史评估结果
  const historyKey = `${resume.id}_${selectedTemplate.value}`
  if (evaluationHistory.value.has(historyKey)) {
    evaluationResult.value = evaluationHistory.value.get(historyKey)
    activeTab.value = 'evaluation'
  } else {
    evaluationResult.value = null
    activeTab.value = 'template'
  }
}, 100)

const handleTemplateSelect = debounce(async (template) => {
  // 更新选中状态
  selectedTemplate.value = template.id
  ElMessage.success(`已选择职位模板：${template.name}`)
  
  // 检查是否有历史评估结果
  const historyKey = `${selectedResumeId.value}_${template.id}`
  if (evaluationHistory.value.has(historyKey)) {
    evaluationResult.value = evaluationHistory.value.get(historyKey)
    activeTab.value = 'evaluation'
  } else {
    evaluationResult.value = null
    activeTab.value = 'template'
  }
}, 100)

// 优化监听器
watch([selectedResumeId, selectedTemplate], async ([resumeId, templateId]) => {
  if (!resumeId) {
    currentStep.value = 0
  } else if (!templateId) {
    currentStep.value = 1
  } else {
    currentStep.value = 2
  }
}, { immediate: true })

// 监听评估结果变化
watch(evaluationResult, (result) => {
  if (result) {
    currentStep.value = 3
  }
})

// 获取表格行的类名
const getRowClassName = ({ row }) => {
  return row.id === selectedTemplate.value ? 'selected-row' : ''
}

// 处理表格行点击
const handleTemplateRowClick = (row) => {
  handleTemplateSelect(row)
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
    if (response.data.status === 200) {
      resumes.value = response.data.data
    } else {
      throw new Error(response.data.msg || '获取简历列表失败')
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
          level: parseInt(skill.level)
        }))
    }
    
    // 验证必填字段
    if (!positionData.name || !positionData.type || !positionData.education) {
      ElMessage.error('请填写所有必填字段')
      return
    }
    
    // 验证学历值
    const validEducationValues = ['college', 'bachelor', 'master', 'phd']
    if (!validEducationValues.includes(positionData.education)) {
      ElMessage.error('请选择有效的学历要求')
      return
    }
    
    // 验证至少添加一个技能
    if (positionData.skills.length === 0) {
      ElMessage.error('请至少添加一个技能要求')
      return
    }

    // 验证技能等级范围
    const invalidSkills = positionData.skills.filter(skill => skill.level < 1 || skill.level > 3)
    if (invalidSkills.length > 0) {
      ElMessage.error('技能等级必须在1-3之间')
      return
    }

    // 打印请求数据，用于调试
    console.log('创建职位请求数据:', positionData)
    
    const response = await api.createPosition(positionData)
    console.log('创建职位响应:', response)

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
    education: 'bachelor', // 设置默认值为本科
    description: '',
    skills: []
  }
}

// 开始评估
const handleStartEvaluation = async () => {
  if (!selectedResumeId.value || !selectedTemplate.value) {
    ElMessage.warning('请选择简历和职位模板')
    return
  }

  try {
    evaluationLoading.value = true
    const loadingInstance = ElLoading.service({
      lock: true,
      text: '正在评估中，请稍候...',
      background: 'rgba(0, 0, 0, 0.7)'
    })

    const response = await api.evaluateResumeWithPosition(
      selectedResumeId.value,
      selectedTemplate.value
    )

    loadingInstance.close()
    evaluationLoading.value = false

    if (response.data.status === 200 || response.data.code === 200) {
      if (response.data.data && response.data.data.evaluation_result) {
        // 先保存评估结果
        const result = response.data.data.evaluation_result
        
        // 保存到评估历史
        const historyKey = `${selectedResumeId.value}_${selectedTemplate.value}`
        evaluationHistory.value.set(historyKey, result)
        
        ElMessage.success('评估完成')
        
        // 设置评估结果
        evaluationResult.value = result
        
        // 先切换标签页
        activeTab.value = 'evaluation'
        
        // 确保组件渲染完成后触发布局更新
        nextTick(() => {
          setTimeout(() => {
            try {
              window.dispatchEvent(new Event('resize'))
            } catch (e) {
              console.log('忽略 resize 事件错误')
            }
          }, 300)
        })
      } else {
        ElMessage.error('评估结果格式不正确，请重试')
        console.error('评估结果格式不正确:', response.data)
      }
    } else {
      const errorMsg = response.data.msg || response.data.message || '评估失败'
      ElMessage.error(errorMsg)
      console.error('评估失败:', errorMsg)
      
      // 如果是模型调用失败，给出更具体的提示
      if (errorMsg.includes('模型调用失败')) {
        ElMessage({
          type: 'info',
          message: '模型服务暂时不可用，请稍后再试',
          duration: 5000
        })
      }
    }
  } catch (error) {
    evaluationLoading.value = false
    console.error('评估失败:', error)
    
    // 获取详细错误信息
    const errorMsg = error.response?.data?.msg || 
                    error.response?.data?.message || 
                    error.message || 
                    '评估失败，请重试'
    
    ElMessage.error(errorMsg)
    
    // 如果是网络错误，给出更具体的提示
    if (error.message && error.message.includes('Network Error')) {
      ElMessage({
        type: 'info',
        message: '网络连接失败，请检查网络连接后重试',
        duration: 5000
      })
    }
  }
}

// 重置评估
const resetEvaluation = () => {
  // 先保存当前评估结果的引用，以便在切换回来时恢复
  const currentResult = evaluationResult.value
  const historyKey = `${selectedResumeId.value}_${selectedTemplate.value}`
  
  // 先切换到模板标签页
  activeTab.value = 'template'
  
  // 使用更长的延迟确保 DOM 更新后再清空评估结果
  setTimeout(() => {
    // 暂时清空评估结果，以便切换标签页时不会出现渲染问题
    evaluationResult.value = null
    
    // 再次触发布局更新
    nextTick(() => {
      setTimeout(() => {
        try {
          window.dispatchEvent(new Event('resize'))
          
          // 确保布局更新后，将评估结果重新保存到历史记录中
          if (currentResult) {
            evaluationHistory.value.set(historyKey, currentResult)
          }
        } catch (e) {
          console.log('忽略 resize 事件错误')
        }
      }, 300)
    })
  }, 300)
}

// 添加删除模板方法
const handleDeleteTemplate = async (template) => {
  try {
    // 添加确认对话框
    await ElMessageBox.confirm(
      `确定要删除职位模板"${template.name}"吗？`,
      '提示',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    // 调用删除 API
    const response = await api.deletePosition(template.id)
    
    if (response.data.status === 200 || response.data.code === 200) {
      ElMessage.success('删除成功')
      // 从列表中移除该模板
      const index = positionTemplates.value.findIndex(t => t.id === template.id)
      if (index > -1) {
        positionTemplates.value.splice(index, 1)
      }
      
      // 如果删除的是当前选中的模板，清空选中状态
      if (selectedTemplate.value === template.id) {
        selectedTemplate.value = null
      }
    } else {
      ElMessage.error(response.data.msg || response.data.message || '删除失败')
    }
  } catch (error) {
    if (error !== 'cancel') {  // 忽略取消操作的错误
      console.error('删除模板失败:', error)
      ElMessage.error('删除失败，请重试')
    }
  }
}

// 添加全局错误处理器来忽略 ResizeObserver 警告
const ignoreResizeObserverError = () => {
  // 捕获 error 事件
  window.addEventListener('error', (e) => {
    if (e.message && e.message.includes('ResizeObserver')) {
      e.stopPropagation()
      e.preventDefault()
      console.log('已忽略 ResizeObserver 错误:', e.message)
      return false
    }
  }, true)
  
  // 捕获 unhandledrejection 事件
  window.addEventListener('unhandledrejection', (event) => {
    if (event.reason && event.reason.message && event.reason.message.includes('ResizeObserver')) {
      event.preventDefault()
      console.log('已忽略 ResizeObserver Promise 错误:', event.reason.message)
      return false
    }
  }, true)
  
  // 重写 console.error 以过滤 ResizeObserver 错误
  const originalConsoleError = console.error
  console.error = function(...args) {
    if (args.length > 0 && 
        typeof args[0] === 'string' && 
        args[0].includes('ResizeObserver')) {
      console.log('已忽略 ResizeObserver 控制台错误')
      return
    }
    originalConsoleError.apply(console, args)
  }
}

// 添加标签页切换处理函数
const handleTabChange = (tab) => {
  // 在切换到模板标签页时，确保评估结果不会干扰渲染
  if (tab === 'template') {
    // 使用 nextTick 确保 DOM 更新后再执行
    nextTick(() => {
      // 延迟触发重新布局，给组件足够的时间完成渲染
      setTimeout(() => {
        try {
          // 在触发 resize 事件前，先临时禁用 ResizeObserver
          const originalResizeObserver = window.ResizeObserver
          window.ResizeObserver = class MockResizeObserver {
            constructor(callback) {
              this.callback = callback
            }
            observe() {}
            unobserve() {}
            disconnect() {}
          }
          
          // 触发 resize 事件
          window.dispatchEvent(new Event('resize'))
          
          // 恢复 ResizeObserver
          setTimeout(() => {
            window.ResizeObserver = originalResizeObserver
          }, 100)
        } catch (e) {
          console.log('忽略 resize 事件错误')
        }
      }, 300)
    })
  } else if (tab === 'evaluation') {
    // 评估结果标签页也需要特殊处理
    // 确保有评估结果
    const historyKey = `${selectedResumeId.value}_${selectedTemplate.value}`
    if (evaluationHistory.value.has(historyKey) && !evaluationResult.value) {
      // 恢复评估结果
      evaluationResult.value = evaluationHistory.value.get(historyKey)
    }
    
    nextTick(() => {
      setTimeout(() => {
        try {
          window.dispatchEvent(new Event('resize'))
        } catch (e) {
          console.log('忽略 resize 事件错误')
        }
      }, 300)
    })
  }
}

// 添加导航方法
const navigateToSchedule = () => {
  router.push('/schedule')
}

// 添加保存评估结果的方法
const saveEvaluationResult = async (evaluationData) => {
  try {
    const response = await fetch('/resume/save-evaluation', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        resumeId: resumeId,
        evaluation: {
          totalMatch: evaluationData.totalMatch,
          educationStatus: evaluationData.educationStatus,
          educationDetails: evaluationData.educationDetails,
          skillsEvaluation: evaluationData.skillsEvaluation
        }
      })
    });

    const data = await response.json();
    if (data.status === 200) {
      ElMessage.success('评估结果保存成功');
    } else {
      ElMessage.error(data.msg || '保存失败');
    }
  } catch (error) {
    console.error('保存评估结果失败:', error);
    ElMessage.error('保存失败，请重试');
  }
}

// 添加获取已保存评估结果的方法
const getEvaluationResult = async () => {
  try {
    const response = await fetch(`/resume/evaluation/${resumeId}`);
    const data = await response.json();
    if (data.status === 200) {
      // 使用已保存的评估结果更新界面
      updateEvaluationDisplay(data.data);
    }
  } catch (error) {
    console.error('获取评估结果失败:', error);
  }
}

// 在评估完成时调用保存方法
const handleEvaluationComplete = async () => {
  saving.value = true
  try {
    await saveEvaluationResult(getCurrentEvaluation())
  } finally {
    saving.value = false
  }
}

// 在组件挂载时获取已保存的评估结果
onMounted(async () => {
  if (fromScreening.value && resumeId.value) {
    try {
      // 获取简历信息
      const response = await api.getResumeDetail(resumeId.value)
      if (response.data.status === 200) {
        // 更新待分析简历列表
        if (resumes.value) {
          resumes.value = [...resumes.value, response.data.data]
        } else {
          resumes.value = [response.data.data]
        }
        
        // 自动选中该简历
        selectedResumeId.value = response.data.data.id
        evaluationResult.value = response.data.data.evaluation_result
        
        ElMessage.success('简历已添加到待分析列表')
      } else {
        ElMessage.error(response.data.msg || '获取简历信息失败')
      }
    } catch (error) {
      console.error('获取简历信息失败:', error)
      ElMessage.error('获取简历信息失败，请重试')
    }
  }
  
  // 获取所有简历列表
  await fetchResumeList()
})

// 更新评估显示的方法
const updateEvaluationDisplay = (evaluationData) => {
  // 根据你的界面结构更新显示
  if (evaluationData) {
    totalMatch.value = evaluationData.totalMatch;
    educationStatus.value = evaluationData.educationStatus;
    educationDetails.value = evaluationData.educationDetails;
    skillsEvaluation.value = evaluationData.skillsEvaluation;
  }
}

// 添加保存状态
const saving = ref(false)

// 获取当前评估数据
const getCurrentEvaluation = () => {
  return {
    totalMatch: totalMatch.value,
    educationStatus: educationStatus.value,
    educationDetails: educationDetails.value,
    skillsEvaluation: skillsEvaluation.value
  }
}
</script>

<style scoped>
.evaluation-container {
  height: 100vh;
  background-color: #f5f7fa;
  display: flex;
  flex-direction: column;
  position: relative;
}

.evaluation-header {
  background-color: #fff;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 20px;
  position: relative;
  z-index: 1;
}

.steps-guide {
  flex-shrink: 0;
}

.main-container {
  flex: 1;
  position: relative;
  display: flex;
  min-height: 0;
}

.evaluation-aside {
  width: 280px;
  background-color: #fff;
  border-right: 1px solid #e6e6e6;
  display: flex;
  flex-direction: column;
  position: relative;
}

.aside-header {
  padding: 20px;
  flex-shrink: 0;
}

.resume-list {
  flex: 1;
  position: relative;
  overflow: hidden;
}

:deep(.el-scrollbar) {
  height: 100%;
}

:deep(.el-scrollbar__wrap) {
  overflow-x: hidden;
}

.app-main {
  flex: 1;
  position: relative;
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.main-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-height: 0;
  padding: 0;
  background-color: #fff;
  border-radius: 4px;
}

:deep(.el-tabs) {
  height: 100%;
  display: flex;
  flex-direction: column;
}

:deep(.el-tabs__header) {
  margin: 0;
  padding: 0 20px;
  background-color: #fff;
  border-bottom: 1px solid #e4e7ed;
}

:deep(.el-tabs__content) {
  flex: 1;
  overflow: hidden;
  position: relative;
}

:deep(.el-tab-pane) {
  height: 100%;
  overflow: auto;
  padding: 20px;
}

.evaluation-content {
  position: relative;
  height: 100%;
  overflow: auto;
  contain: content;
}

/* 优化表格布局 */
.position-list {
  margin-top: 20px;
  margin-bottom: 80px;
  background-color: #fff;
  border-radius: 4px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
  overflow: auto;
}

:deep(.el-table) {
  width: 100%;
}

:deep(.el-table__body-wrapper) {
  overflow-x: auto;
  min-height: 200px;
}

/* 优化卡片布局 */
.el-card {
  position: relative;
  height: 100%;
  display: flex;
  flex-direction: column;
}

:deep(.el-card__body) {
  flex: 1;
  position: relative;
  overflow: auto;
}

/* 添加性能优化相关的样式 */
:deep(.el-table__inner-wrapper) {
  height: auto !important;
}

:deep(.el-scrollbar__view) {
  height: 100%;
  contain: content;
}

:deep(.el-tabs__content),
:deep(.el-tab-pane) {
  contain: content;
}

/* 优化渲染性能 */
.resume-item,
.skill-item,
.evaluation-header,
.card-header {
  contain: layout style paint;
}

.evaluation-header {
  background-color: #fff;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 20px;
  position: relative;
  z-index: 1;
}

.header-left {
  display: flex;
  align-items: center;
}

.app-title {
  font-size: 18px;
  font-weight: 600;
  margin-left: 10px;
}

.header-right {
  display: flex;
  gap: 12px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.score-card,
.education-card,
.skills-card,
.suggestion-card {
  margin-bottom: 20px;
}

.score-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 20px;
}

.score-detail {
  margin-top: 16px;
  text-align: center;
}

.score-tag {
  margin-left: 8px;
}

.skills-content {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.skill-item {
  border-bottom: 1px solid #eee;
  padding-bottom: 16px;
}

.skill-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.skill-name {
  font-weight: 500;
  font-size: 16px;
}

.skill-detail {
  padding-left: 16px;
}

.skill-detail p {
  margin: 4px 0;
}

.strength-weakness {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
  margin-bottom: 20px;
}

.strengths h4,
.weaknesses h4 {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 12px;
}

.strengths ul,
.weaknesses ul {
  padding-left: 20px;
  margin: 0;
}

.strengths li,
.weaknesses li {
  margin-bottom: 8px;
}

.overall-comments,
.interview-suggestions {
  margin-top: 20px;
}

.overall-comments h4,
.interview-suggestions h4 {
  margin-bottom: 12px;
}

.interview-suggestions ul {
  padding-left: 20px;
  margin: 0;
}

.interview-suggestions li {
  margin-bottom: 8px;
}

.start-evaluation-btn {
  margin: 0;
  min-width: 120px;
}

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

.empty-evaluation {
  height: 100%;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  padding: 20px;
}

.empty-icon {
  font-size: 60px;
  color: var(--el-color-info-light-5);
}

.empty-hint {
  margin-top: 20px;
  color: var(--el-color-info);
}

.empty-hint p {
  margin: 8px 0;
}

.resume-item {
  padding: 10px;
  cursor: pointer;
  transition: all 0.3s ease;
  position: relative;
}

.resume-item:hover {
  transform: translateY(-2px);
}

.resume-item.active {
  background-color: var(--el-color-primary-light-9);
}

.resume-item.active::before {
  content: '';
  position: absolute;
  left: 0;
  top: 0;
  bottom: 0;
  width: 4px;
  background-color: var(--el-color-primary);
}

.resume-card-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
}

.resume-info {
  flex: 1;
}

.resume-info h3 {
  margin: 0 0 8px 0;
  font-size: 16px;
  color: var(--el-text-color-primary);
}

.resume-date {
  margin: 0;
  font-size: 12px;
  color: var(--el-text-color-secondary);
}

/* 优化标签页布局 */
:deep(.el-tabs) {
  height: 100%;
  display: flex;
  flex-direction: column;
}

:deep(.el-tabs__header) {
  margin: 0;
  padding: 0 20px;
  background-color: #fff;
  border-bottom: 1px solid #e4e7ed;
}

:deep(.el-tabs__content) {
  flex: 1;
  overflow: hidden;
  position: relative;
}

:deep(.el-tab-pane) {
  height: 100%;
  overflow: auto;
  padding: 20px;
}

/* 优化表格容器 */
.position-list {
  margin-top: 20px;
  background-color: #fff;
  border-radius: 4px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
  overflow: auto;
}

:deep(.el-table) {
  width: 100%;
}

:deep(.el-table__body-wrapper) {
  overflow-x: auto;
  min-height: 200px;
}

/* 优化内容区域布局 */
.main-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-height: 0;
  background-color: #fff;
  border-radius: 4px;
}

.position-header {
  padding: 20px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  background-color: #fff;
}

.template-hint {
  margin: 20px;
  display: flex;
  justify-content: center;
}

.action-hint {
  position: fixed;
  bottom: 0;
  left: 280px;
  right: 0;
  padding: 16px 20px;
  background-color: #fff;
  box-shadow: 0 -2px 8px rgba(0, 0, 0, 0.1);
  z-index: 10;
  display: flex;
  align-items: center;
  justify-content: space-between;
  transition: all 0.3s ease;
}

.action-hint :deep(.el-alert) {
  margin-right: 20px;
  flex: 1;
}

/* 优化技能标签样式 */
.skill-tag {
  margin: 2px 4px;
}

/* 优化表格行样式 */
:deep(.el-table .selected-row) {
  background-color: var(--el-color-primary-light-9);
}

:deep(.el-table .el-table__row:hover) {
  cursor: pointer;
}

.evaluation-actions {
  margin-top: 20px;
  text-align: right;
}
</style> 
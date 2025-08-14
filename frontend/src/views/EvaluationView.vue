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
                    <span v-if="selectedTemplates.length > 0" class="selected-count">
                      （已选择 {{ selectedTemplates.length }} 个）
                    </span>
                  </h3>
                  <div class="header-actions">
                    <el-button 
                      v-if="selectedTemplates.length > 0" 
                      @click="clearSelection"
                      size="small"
                    >
                      清空选择
                    </el-button>
                    <el-button type="primary" @click="showTemplateDialog = true">
                      <el-icon><Plus /></el-icon>添加模板
                    </el-button>
                  </div>
                </div>

                <div class="position-list">
                  <el-table 
                    :data="positionTemplates" 
                    style="width: 100%"
                    @selection-change="handleSelectionChange"
                    :row-class-name="getRowClassName"
                    ref="multipleTableRef"
                  >
                    <el-table-column type="selection" width="55" />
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
                        <div style="display: flex; flex-wrap: wrap; gap: 4px; align-items: center;">
                          <el-tag
                            v-for="skill in scope.row.skills"
                            :key="skill.id || skill.name"
                            size="small"
                            :type="getSkillLevelType(skill.level)"
                            class="skill-tag"
                          >
                            {{ skill.name }} ({{ getSkillLevelText(skill.level) }})
                          </el-tag>
                        </div>
                      </template>
                    </el-table-column>
                    <el-table-column label="操作" width="100">
                      <template #default="scope">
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
                      <el-button type="success" @click="handleExport">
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
                            <span>综合评分</span>
                            <el-tooltip content="基于简历完整度、技能匹配度、工作经验等多维度评分">
                              <el-icon><QuestionFilled /></el-icon>
                            </el-tooltip>
                          </div>
                        </template>
                        <div class="score-content">
                          <div class="score-visualization">
                            <el-progress
                              type="dashboard"
                              :percentage="evaluationResult?.overall_match_score || 0"
                              :color="getMatchScoreColor"
                              :width="140"
                              :stroke-width="12"
                            />
                            <div class="score-detail">
                              <div class="score-value">
                                {{ Math.round((evaluationResult?.overall_match_score || 0) / 10) }}
                                <span class="score-max">/ 10</span>
                              </div>
                              <div class="score-evaluation">
                                <el-tag :type="getScoreType(evaluationResult?.overall_match_score || 0)" class="score-tag">
                                  {{ getMatchScoreLabel(evaluationResult?.overall_match_score || 0) }}
                                </el-tag>
                              </div>
                            </div>
                          </div>
                        </div>
                      </el-card>
                    </el-col>

                    <el-col :span="12">
                      <el-card class="position-card">
                        <template #header>
                          <div class="card-header">
                            <span>面试岗位</span>
                          </div>
                        </template>
                        <div class="position-content">
                          <div class="position-header">
                            <div class="position-title">
                              <h3>{{ getSelectedTemplateNames() }}</h3>
                              <el-tag type="info" effect="plain" class="position-type">
                                {{ selectedTemplates.length > 1 ? '多职位评估' : '单职位评估' }}
                              </el-tag>
                            </div>
                            <div class="position-match">
                              <div class="match-label">岗位匹配度</div>
                              <div class="match-value">
                                <span class="match-percent">{{ evaluationResult?.overall_match_score || 0 }}%</span>
                                <el-progress 
                                  :percentage="evaluationResult?.overall_match_score || 0" 
                                  :color="getMatchScoreColor"
                                  :stroke-width="8"
                                  class="match-progress"
                                  :show-text="false"
                                />
                              </div>
                            </div>
                          </div>
                          <div v-if="evaluationResult?.best_fit_position" class="best-fit-position">
                            <div class="template-label">最适合的职位</div>
                            <div class="template-value">
                              <el-tag type="success" effect="light" class="template-tag">
                                {{ evaluationResult.best_fit_position }}
                              </el-tag>
                            </div>
                          </div>
                        </div>
                      </el-card>
                    </el-col>
                  </el-row>

                  <!-- 技能匹配度分析 -->
                  <el-row style="margin-top: 12px;">
                    <el-col :span="24">
                      <el-card class="analysis-card">
                        <template #header>
                          <div class="card-header">
                            <span>技能匹配度分析</span>
                          </div>
                        </template>
                        <div class="skills-content">
                          <div class="skills-grid">
                            <div v-for="skill in evaluationResult?.skills_evaluation || []" 
                                :key="skill.skill_name" 
                                class="skill-item">
                              <div class="skill-header">
                                <span class="skill-name">
                                  {{ skill.skill_name }}
                                  <span v-if="skill.position_name" class="skill-position">({{ skill.position_name }})</span>
                                </span>
                                <el-tag size="small" :type="getSkillScoreType(skill.score)">
                                  {{ skill.score }}/5
                                </el-tag>
                              </div>
                              <div class="skill-levels">
                                <span class="level-label">期望：{{ skill.expected_level }}</span>
                                <span class="level-separator">→</span>
                                <span class="level-label">实际：{{ skill.actual_level }}</span>
                              </div>
                              <el-progress 
                                :percentage="skill.score * 20" 
                                :color="getMatchScoreColor"
                              />
                              <p class="skill-description">{{ skill.comments }}</p>
                            </div>
                          </div>
                        </div>
                      </el-card>
                    </el-col>
                  </el-row>

                  <!-- 教育背景评估 -->
                  <el-row :gutter="20" class="detail-row">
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
                          </div>
                          <div class="education-detail" v-if="evaluationResult?.education_info">
                            <el-descriptions :column="1" border size="small">
                              <el-descriptions-item label="最高学历">
                                <el-tag type="info">{{ evaluationResult.education_info.highest_degree || '未知' }}</el-tag>
                              </el-descriptions-item>
                              <el-descriptions-item label="毕业院校">
                                <span class="school-name">{{ evaluationResult.education_info.school || '未知' }}</span>
                              </el-descriptions-item>
                              <el-descriptions-item label="专业">
                                {{ evaluationResult.education_info.major || '未知' }}
                              </el-descriptions-item>
                              <el-descriptions-item label="毕业时间">
                                {{ evaluationResult.education_info.graduation_year || '未知' }}
                              </el-descriptions-item>
                            </el-descriptions>
                          </div>
                          <div class="match-comments" v-if="evaluationResult?.education_match?.comments">
                            <p>{{ evaluationResult.education_match.comments }}</p>
                          </div>
                        </div>
                      </el-card>
                    </el-col>

                    <el-col :span="12">
                      <el-card class="experience-card">
                        <template #header>
                          <div class="card-header">
                            <span>工作经验评估</span>
                          </div>
                        </template>
                        <div class="experience-content">
                          <el-timeline v-if="evaluationResult?.work_experiences && evaluationResult.work_experiences.length > 0">
                            <el-timeline-item
                              v-for="exp in evaluationResult.work_experiences"
                              :key="exp.id || exp.company"
                              :timestamp="exp.period"
                              :type="getExperienceType(exp.relevance)"
                            >
                              <h4>{{ exp.company }} - {{ exp.position }}</h4>
                              <p class="exp-description">{{ exp.description }}</p>
                              <div class="exp-relevance">
                                <span>相关度：</span>
                                <el-progress 
                                  :percentage="(exp.relevance || 0.5) * 100" 
                                  :stroke-width="6"
                                  :color="getMatchScoreColor"
                                  :show-text="false"
                                  style="flex: 1;"
                                />
                                <span class="relevance-value">{{ Math.round((exp.relevance || 0.5) * 100) }}%</span>
                              </div>
                              <div class="exp-tags" v-if="exp.keywords && exp.keywords.length > 0">
                                <el-tag 
                                  v-for="tag in exp.keywords" 
                                  :key="tag"
                                  size="small"
                                  class="exp-tag"
                                >
                                  {{ tag }}
                                </el-tag>
                              </div>
                            </el-timeline-item>
                          </el-timeline>
                          <div v-else class="experience-summary">
                            <h4>经验匹配度</h4>
                            <el-progress
                              :percentage="calculateExperienceMatch()"
                              :color="getMatchScoreColor"
                              :stroke-width="10"
                            />
                            <p class="experience-comments">
                              基于候选人的工作经历与职位要求的匹配程度评估
                            </p>
                          </div>
                        </div>
                      </el-card>
                    </el-col>
                  </el-row>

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
                            <div class="suggestions-list">
                              <div 
                                v-for="(suggestion, index) in formatInterviewSuggestions(evaluationResult?.interview_suggestions || [])"
                                :key="index"
                                class="suggestion-item"
                              >
                                <div class="suggestion-number">{{ index + 1 }}.</div>
                                <div class="suggestion-text">{{ suggestion.content || suggestion }}</div>
                              </div>
                            </div>
                          </div>
                    </div>
                  </el-card>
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
import { Plus, Search, Delete, Document, Download, RefreshRight, QuestionFilled, CircleCheckFilled, WarningFilled, Calendar, Check } from '@element-plus/icons-vue'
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
const selectedResumeId = ref(sessionStorage.getItem('evaluationResumeId') || null)
const selectedTemplates = ref([])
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
// 添加表格引用
const multipleTableRef = ref(null)
// 添加恢复选择标志
const isRestoringSelection = ref(false)

// 计算属性：控制底部操作提示栏的显示和内容
const shouldShowActionHint = computed(() => {
  // 操作提示栏仅在选择了简历且在"选择职位模板"标签页时显示
  return !!(selectedResumeId.value && activeTab.value === 'template');
});

const actionHintTitle = computed(() => {
  if (!selectedResumeId.value) {
    // 此情况理论上不应触发，因为 shouldShowActionHint 会先判断 selectedResumeId
    return '请先选择一份简历';
  }
  if (selectedTemplates.value.length === 0) {
    return '请选择至少一个职位模板以继续';
  }
  if (evaluationLoading.value) {
    return '正在评估中，请稍候...';
  }
  // 生成所有选中模板组合的历史key
  const historyKey = `${selectedResumeId.value}_${selectedTemplates.value.sort().join('_')}`;
  if (evaluationHistory.value.has(historyKey) && activeTab.value === 'template') {
    return '该组合已评估，可直接查看结果或点击下方按钮重新评估';
  }
  return `已选择 ${selectedTemplates.value.length} 个职位模板，准备开始评估`;
});

const actionHintType = computed(() => {
  if (!selectedResumeId.value || selectedTemplates.value.length === 0) {
    return 'info';
  }
  if (evaluationLoading.value) {
    return 'info';
  }
  const historyKey = `${selectedResumeId.value}_${selectedTemplates.value.sort().join('_')}`;
  if (evaluationHistory.value.has(historyKey) && activeTab.value === 'template') {
    return 'warning';
  }
  return 'success';
});

const canStartEvaluation = computed(() => {
  return !!(
    selectedResumeId.value &&
    selectedTemplates.value.length > 0 &&
    !evaluationLoading.value &&
    activeTab.value === 'template'
  );
});

// 添加显示评估标签页的计算属性
const showEvaluationTab = computed(() => {
  // 如果有评估结果，则显示评估标签页
  if (evaluationResult.value) {
    return true
  }
  
  // 如果没有评估结果，但有历史评估结果，也显示评估标签页
  if (selectedResumeId.value && selectedTemplates.value.length > 0) {
    const historyKey = `${selectedResumeId.value}_${selectedTemplates.value.sort().join('_')}`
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
  if (!selectedTemplates.value.length) return ''
  const templates = positionTemplates.value.filter(t => selectedTemplates.value.includes(t.id))
  return templates.map(t => t.name).join(', ')
}

// 添加新的方法：获取选中的职位模板名称（复数形式）
const getSelectedTemplateNames = () => {
  return getSelectedTemplateName()
}

// 获取匹配分数颜色
const getMatchScoreColor = (percentage) => {
  if (percentage < 60) return '#F56C6C'
  if (percentage < 80) return '#E6A23C'
  return '#67C23A'
}

// 获取分数类型
const getScoreType = (score) => {
  if (score < 60) return 'danger'
  if (score < 80) return 'warning'
  return 'success'
}

// 获取匹配分数标签
const getMatchScoreLabel = (score) => {
  if (score >= 80) return '高度匹配'
  if (score >= 60) return '基本匹配'
  return '匹配度低'
}

// 获取技能分数类型
const getSkillScoreType = (score) => {
  if (score <= 2) return 'danger'
  if (score <= 3) return 'warning'
  return 'success'
}

// 计算经验匹配度
const calculateExperienceMatch = () => {
  if (!evaluationResult.value || !evaluationResult.value.skills_evaluation) {
    return 0
  }
  // 基于技能评分计算经验匹配度
  const avgScore = evaluationResult.value.skills_evaluation.reduce((sum, skill) => sum + skill.score, 0) / evaluationResult.value.skills_evaluation.length
  return Math.round(avgScore * 20) // 将1-5分转换为0-100%
}

// 格式化面试建议
const formatInterviewSuggestions = (suggestions) => {
  if (!suggestions || !Array.isArray(suggestions)) return []
  return suggestions.map((suggestion) => {
    // 如果建议是字符串，直接返回
    if (typeof suggestion === 'string') {
      // 如果有冒号，去掉冒号前的标题部分
      const colonIndex = suggestion.indexOf('：')
      if (colonIndex > 0) {
        return suggestion.substring(colonIndex + 1).trim()
      }
      return suggestion
    }
    // 如果是对象格式，返回内容
    return suggestion.content || suggestion
  })
}

// 导出报告
const handleExport = () => {
  if (!evaluationResult.value) {
    ElMessage.warning('暂无评估结果可导出')
    return
  }
  ElMessage.success('报告导出中...')
  // TODO: 实现导出逻辑
}

// 安排面试
const handleScheduleInterview = () => {
  if (!selectedResumeId.value) {
    ElMessage.warning('请先选择简历')
    return
  }
  // 跳转到日程管理页面
  router.push({
    name: 'schedule',
    query: {
      resumeId: selectedResumeId.value,
      resumeName: getSelectedResumeName()
    }
  })
}

// 获取经验类型（用于时间轴的颜色）
const getExperienceType = (relevance) => {
  if (relevance >= 0.8) return 'success'
  if (relevance >= 0.5) return 'warning'
  return 'info'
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
  
  // 更新选中状态
  selectedResumeId.value = resume.id
  // 保存到 sessionStorage
  sessionStorage.setItem('evaluationResumeId', resume.id)
  
  // 清空之前选择的模板
  selectedTemplates.value = []
  if (multipleTableRef.value) {
    multipleTableRef.value.clearSelection()
  }
  
  // 检查是否有已保存的评估结果
  try {
    console.log('检查评估结果是否存在，简历ID:', resume.id)
    const checkResponse = await api.checkEvaluationExists(resume.id)
    console.log('检查响应:', checkResponse.data)
    
    if (checkResponse.data.status === 200 && checkResponse.data.data.exists) {
      console.log('发现已保存的评估结果，文件:', checkResponse.data.data.files)
      
      // 获取第一个评估结果（如果有多个的话）
      const getResponse = await api.getEvaluationFile(resume.id)
      console.log('获取评估结果响应:', getResponse.data)
      
      if (getResponse.data.status === 200 && getResponse.data.data.length > 0) {
        // 使用最新的评估结果
        const latestEvaluation = getResponse.data.data[getResponse.data.data.length - 1]
        console.log('加载的评估数据:', latestEvaluation)
        
        // 先设置评估结果和模板ID
        evaluationResult.value = latestEvaluation.evaluationResult
        selectedTemplates.value = latestEvaluation.templateIds
        
        // 将评估结果保存到历史记录中，避免 handleSelectionChange 重复设置
        const historyKey = `${resume.id}_${latestEvaluation.templateIds.sort().join('_')}`
        evaluationHistory.value.set(historyKey, latestEvaluation.evaluationResult)
        
        // 使用 nextTick 确保 DOM 更新后再进行后续操作
        await nextTick()
        
        // 恢复表格选择状态
        if (multipleTableRef.value && selectedTemplates.value.length > 0) {
          isRestoringSelection.value = true  // 设置标志，防止触发额外逻辑
          const selectedRows = positionTemplates.value.filter(template => 
            selectedTemplates.value.includes(template.id)
          )
          console.log('恢复选择的模板:', selectedRows)
          selectedRows.forEach(row => {
            multipleTableRef.value.toggleRowSelection(row, true)
          })
          // 恢复完成后重置标志
          await nextTick()
          isRestoringSelection.value = false
        }
        
        // 再次使用 nextTick 确保所有更新完成后切换标签页
        await nextTick()
        activeTab.value = 'evaluation'
        console.log('切换到评估结果标签页')
        console.log('评估结果加载完成')
        return  // 添加 return，避免执行后面的清空操作
      } else {
        console.log('没有找到评估数据或数据为空')
      }
    } else {
      console.log('没有已保存的评估结果')
    }
  } catch (error) {
    console.error('检查评估结果失败:', error)
    console.error('错误详情:', error.response?.data || error.message)
    // 继续正常流程
  }
  
  // 如果没有已保存的评估结果，清空并显示模板选择
  evaluationResult.value = null
  activeTab.value = 'template'
}, 100)

// 处理表格多选变化
const handleSelectionChange = (selection) => {
  selectedTemplates.value = selection.map(item => item.id)
  console.log(`[handleSelectionChange] Selected templates: ${selectedTemplates.value.join(', ')}`)
  
  // 如果正在恢复选择，不执行额外逻辑
  if (isRestoringSelection.value) {
    return
  }
  
  // 检查是否有历史评估结果
  if (selectedTemplates.value.length > 0 && selectedResumeId.value) {
    const historyKey = `${selectedResumeId.value}_${selectedTemplates.value.sort().join('_')}`
    if (evaluationHistory.value.has(historyKey)) {
      evaluationResult.value = evaluationHistory.value.get(historyKey)
      activeTab.value = 'evaluation'
    } else {
      evaluationResult.value = null
    }
  }
}

// 优化监听器
watch([selectedResumeId, selectedTemplates], async ([resumeId, templates]) => {
  if (!resumeId) {
    currentStep.value = 0
  } else if (!templates || templates.length === 0) {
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
  return selectedTemplates.value.includes(row.id) ? 'selected-row' : ''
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
  if (!selectedResumeId.value || selectedTemplates.value.length === 0) {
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

    const response = await api.evaluateResumeWithPositions(
      selectedResumeId.value,
      selectedTemplates.value
    )

    loadingInstance.close()
    evaluationLoading.value = false

    if (response.data.status === 200 || response.data.code === 200) {
      if (response.data.data && response.data.data.evaluation_result) {
        // 先保存评估结果
        const result = response.data.data.evaluation_result
        
        // 保存到评估历史
        const historyKey = `${selectedResumeId.value}_${selectedTemplates.value.sort().join('_')}`
        evaluationHistory.value.set(historyKey, result)
        
        ElMessage.success('评估完成')
        
        // 设置评估结果
        evaluationResult.value = result
        
        // 保存评估结果到文件
        try {
          await api.saveEvaluationFile(
            selectedResumeId.value,
            selectedTemplates.value,
            result
          )
          console.log('评估结果已保存到文件')
        } catch (error) {
          console.error('保存评估结果到文件失败:', error)
          // 不影响主流程，只是记录错误
        }
        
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
  const historyKey = `${selectedResumeId.value}_${selectedTemplates.value.sort().join('_')}`
  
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
      if (selectedTemplates.value.includes(template.id)) {
        selectedTemplates.value = selectedTemplates.value.filter(id => id !== template.id)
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
    const historyKey = `${selectedResumeId.value}_${selectedTemplates.value.sort().join('_')}`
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
  // 忽略 ResizeObserver 错误
  ignoreResizeObserverError()
  
  // 先获取所有简历列表和职位模板列表
  await fetchResumeList()
  await fetchPositionTemplates()
  
  // 如果有路由参数中的简历ID，自动选中并加载
  if (resumeId.value) {
    const resume = resumes.value.find(r => r.id === parseInt(resumeId.value))
    if (resume) {
      await handleResumeSelect(resume)
    }
  }
  
  // 如果已经有选中的简历ID，尝试加载已保存的评估结果
  else if (selectedResumeId.value) {
    try {
      console.log('尝试加载已保存的评估结果，简历ID:', selectedResumeId.value)
      
      // 确保简历ID是数字类型
      const resumeId = typeof selectedResumeId.value === 'string' 
        ? parseInt(selectedResumeId.value) 
        : selectedResumeId.value
      
      // 首先找到对应的简历对象
      const selectedResume = resumes.value.find(r => r.id === resumeId)
      if (selectedResume) {
        // 使用 handleResumeSelect 方法来加载评估结果
        await handleResumeSelect(selectedResume)
      } else {
        console.log('未找到对应的简历，ID:', resumeId)
      }
    } catch (error) {
      console.error('加载评估结果失败:', error)
    }
  }
  
  // 处理从初筛页面跳转的情况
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
  
  // 初始化表格选择状态
  nextTick(() => {
    if (multipleTableRef.value && selectedTemplates.value.length > 0) {
      isRestoringSelection.value = true  // 设置标志
      // 恢复之前的选择状态
      const selectedRows = positionTemplates.value.filter(template => 
        selectedTemplates.value.includes(template.id)
      )
      selectedRows.forEach(row => {
        multipleTableRef.value.toggleRowSelection(row, true)
      })
      // 恢复完成后重置标志
      nextTick(() => {
        isRestoringSelection.value = false
      })
    }
  })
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

// 添加清空选择的方法
const clearSelection = () => {
  selectedTemplates.value = []
  if (multipleTableRef.value) {
    multipleTableRef.value.clearSelection()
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
  overflow: hidden;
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
  overflow: hidden;
  padding: 0;
}

.evaluation-content {
  position: relative;
  height: 100%;
  overflow-y: auto;
  overflow-x: hidden;
  contain: content;
  padding: 20px;
  padding-bottom: 60px;
  box-sizing: border-box;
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
  display: flex;
  flex-direction: column;
}

/* 特殊处理建议卡片，允许内容自由展开 */
.suggestion-card {
  height: auto !important;
}

.suggestion-card :deep(.el-card__body) {
  overflow: visible !important;
  height: auto !important;
}

:deep(.el-card__body) {
  flex: 1;
  position: relative;
  overflow: visible;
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
  align-items: center;
  justify-content: center;
  padding: 20px;
  height: 200px;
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
  gap: 24px;
  margin-bottom: 24px;
}

.strengths h4,
.weaknesses h4 {
  display: flex;
  align-items: center;
  gap: 8px;
  margin: 0 0 12px;
  color: #303133;
}

.strengths ul,
.weaknesses ul {
  margin: 0;
  padding-left: 20px;
  color: #606266;
}

.strengths li,
.weaknesses li {
  margin-bottom: 8px;
  line-height: 1.5;
}

.overall-comments,
.interview-suggestions {
  margin-top: 20px;
}

.overall-comments h4,
.interview-suggestions h4 {
  margin: 0 0 12px;
  color: #303133;
}

.interview-suggestions {
  margin-bottom: 40px;
}

.suggestions-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.suggestion-item {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  padding: 12px 16px;
  background-color: #f4f4f5;
  border-radius: 8px;
  transition: all 0.3s ease;
}

.suggestion-item:hover {
  background-color: #e9e9eb;
}

.suggestion-number {
  font-weight: 600;
  color: #409EFF;
  font-size: 16px;
  min-width: 24px;
}

.suggestion-text {
  flex: 1;
  line-height: 1.6;
  color: #606266;
  font-size: 14px;
  word-break: break-word;
}

.suggestion-content {
  height: auto !important;
  overflow: visible !important;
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

/* 优化标签页布局 - 已在前面定义 */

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

.position-header .section-title {
  display: flex;
  align-items: center;
  gap: 8px;
}

.selected-count {
  font-size: 14px;
  color: var(--el-color-primary);
  font-weight: normal;
}

.header-actions {
  display: flex;
  gap: 12px;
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
  display: flex;
  justify-content: center;
  gap: 16px;
}

/* 添加评估结果相关样式 */
.score-card,
.position-card,
.analysis-card,
.education-card,
.experience-card,
.suggestion-card {
  margin-bottom: 40px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
  border-radius: 8px;
  transition: all 0.3s ease;
}

.score-card:hover,
.position-card:hover,
.analysis-card:hover,
.education-card:hover,
.experience-card:hover,
.suggestion-card:hover {
  box-shadow: 0 6px 16px rgba(0, 0, 0, 0.1);
  transform: translateY(-2px);
}

.score-content {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20px;
  flex: 1;
  height: 100%;
}

.score-visualization {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 30px;
  width: 100%;
}

.score-detail {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
}

.score-value {
  font-size: 36px;
  font-weight: bold;
  color: #303133;
  margin-bottom: 12px;
  display: flex;
  align-items: baseline;
}

.score-max {
  font-size: 20px;
  font-weight: normal;
  color: #909399;
  margin-left: 5px;
}

.score-evaluation {
  display: flex;
  align-items: center;
}

.score-tag {
  font-size: 16px;
  padding: 6px 16px;
  border-radius: 4px;
  font-weight: 500;
}

.position-content {
  padding: 20px;
  display: flex;
  flex-direction: column;
  justify-content: flex-start;
  height: 200px;
}

.position-header {
  margin-bottom: 20px;
}

.position-title {
  display: flex;
  align-items: center;
  margin-bottom: 16px;
}

.position-title h3 {
  margin: 0;
  font-size: 20px;
  color: #303133;
  margin-right: 10px;
}

.position-type {
  font-size: 12px;
  padding: 0 10px;
}

.position-match {
  margin-top: 16px;
}

.match-label {
  font-size: 14px;
  color: #606266;
  margin-bottom: 8px;
}

.match-value {
  display: flex;
  flex-direction: column;
}

.match-percent {
  font-size: 24px;
  font-weight: bold;
  color: #303133;
  margin-bottom: 8px;
}

.match-progress {
  margin-top: 4px;
}

.best-fit-position {
  margin-top: 24px;
  padding-top: 16px;
  border-top: 1px solid #EBEEF5;
}

.template-label {
  font-size: 14px;
  color: #606266;
  margin-bottom: 12px;
  font-weight: 500;
}

.template-value {
  display: flex;
  align-items: center;
}

.template-tag {
  padding: 8px 16px;
  font-size: 14px;
}

.skills-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 16px;
}

.skill-item {
  margin-bottom: 0;
  padding: 16px;
  border: 1px solid #EBEEF5;
  border-radius: 8px;
  transition: all 0.3s;
  background-color: #fafafa;
}

.skill-item:hover {
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
  background-color: #fff;
}

.skill-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.skill-name {
  font-weight: 500;
  font-size: 16px;
  color: #303133;
}

.skill-position {
  font-size: 14px;
  color: #909399;
  font-weight: normal;
}

.skill-levels {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
}

.level-label {
  padding: 2px 8px;
  background-color: #f4f4f5;
  border-radius: 4px;
}

.level-separator {
  color: #909399;
}

.skill-description {
  margin-top: 8px;
  font-size: 14px;
  color: #606266;
  line-height: 1.5;
}

.detail-row {
  margin-top: 20px;
}

.education-content,
.experience-content {
  padding: 20px;
  max-height: 400px;
  overflow-y: auto;
}

.experience-content::-webkit-scrollbar {
  width: 6px;
}

.experience-content::-webkit-scrollbar-track {
  background: #f1f1f1;
  border-radius: 3px;
}

.experience-content::-webkit-scrollbar-thumb {
  background: #ddd;
  border-radius: 3px;
}

.experience-content::-webkit-scrollbar-thumb:hover {
  background: #ccc;
}

.exp-description {
  color: #606266;
  margin: 8px 0;
  line-height: 1.5;
}

.exp-relevance {
  display: flex;
  align-items: center;
  margin: 12px 0;
  font-size: 14px;
  color: #606266;
  gap: 12px;
}

.relevance-value {
  font-weight: 500;
  color: #303133;
  min-width: 45px;
  text-align: right;
}

.exp-tags {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
  margin-top: 12px;
}

.exp-tag {
  margin: 0;
}

.experience-summary {
  margin-top: 20px;
  padding-top: 16px;
  border-top: 1px solid #EBEEF5;
}

.experience-summary h4 {
  margin: 0 0 12px;
  color: #303133;
}

.experience-comments {
  margin-top: 12px;
  color: #606266;
  line-height: 1.5;
}

.score-card,
.position-card {
  height: 260px;
}

.education-card,
.experience-card {
  height: 320px;
}

/* 移除不必要的滚动条 */
:deep(.el-card__body) {
  height: 100%;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

/* 修复评估标签页的滚动问题 */
:deep(.el-tab-pane[aria-hidden="false"]) {
  height: 100%;
  overflow: hidden;
  padding: 0;
}

/* 优化时间轴样式 */
:deep(.el-timeline) {
  padding-left: 0;
}

:deep(.el-timeline-item__wrapper) {
  padding-left: 28px;
}

:deep(.el-timeline-item__content) {
  padding-bottom: 20px;
}

/* 优化工作经验卡片内的标题 */
.experience-card h4 {
  font-size: 16px;
  margin: 0 0 8px 0;
  color: #303133;
}

.education-match h4,
.experience-summary h4 {
  margin: 0 0 12px;
  color: #303133;
}

.match-comments,
.experience-comments {
  margin-top: 12px;
  color: #606266;
  line-height: 1.5;
}

.education-content {
  padding: 20px;
}

.education-match {
  margin-bottom: 20px;
}

.education-match h4 {
  margin: 0 0 12px;
  color: #303133;
  font-size: 14px;
}

.education-detail {
  margin-bottom: 16px;
}

.school-name {
  font-weight: 500;
  color: #409EFF;
}

:deep(.el-descriptions__label) {
  width: 100px;
  font-weight: 500;
}

:deep(.el-descriptions__content) {
  min-width: 0;
}

.match-comments {
  margin-top: 16px;
  padding: 12px;
  background-color: #f4f4f5;
  border-radius: 4px;
}

.match-comments p {
  margin: 0;
  color: #606266;
  line-height: 1.5;
  font-size: 14px;
}
</style> 
<template>
    <el-container class="app-container">
      <!-- 顶部导航 -->
      <el-header class="app-header">
        <div class="header-left">
          <h1 class="app-title">智能简历评估系统</h1>
          <div class="nav-menu">
            <el-button 
              type="primary" 
              plain 
              :icon="Document"
              @click="$router.push('/screening')"
            >
              简历初筛
            </el-button>
            <el-button type="primary" @click="$router.push('/evaluation')">
              <el-icon><Document /></el-icon>简历评估
            </el-button>
            <el-button type="primary" @click="$router.push('/schedule')">
              <el-icon><Calendar /></el-icon>日程管理
            </el-button>
          </div>
        </div>
        <div class="header-right">
          <el-dropdown @command="handleUserCommand">
            <span class="user-profile">
              <el-avatar :size="32" :src="userAvatar" />
              <span class="username">{{ username }}</span>
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile">个人信息</el-dropdown-item>
                <el-dropdown-item command="settings">系统设置</el-dropdown-item>
                <el-dropdown-item command="logout" divided>退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </el-header>
  
      <el-container class="main-container">
        <!-- 左侧边栏 -->
        <el-aside width="300px" class="app-aside">
          <div class="aside-header">
            <div class="position-filter">
              <el-select
                v-model="selectedPosition"
                placeholder="选择职位"
                class="position-select"
                clearable
                @change="handlePositionChange"
              >
                <el-option
                  v-for="position in positions"
                  :key="position.id"
                  :label="position.name"
                  :value="position.id"
                >
                  <div class="position-option">
                    <span>{{ position.name }}</span>
                  </div>
                </el-option>
              </el-select>
            </div>
            <el-input
              v-model="searchQuery"
              placeholder="搜索简历..."
              prefix-icon="Search"
              clearable
            />
          </div>
  
          <div class="resume-list">
            <el-scrollbar>
              <!-- 未分析简历列表 -->
              <div v-if="pendingResumes.length" class="pending-resumes">
                <div class="pending-header">
                  <h3>待分析简历</h3>
                  <el-button type="primary" size="small" @click="handleAnalyzeAll">
                    全部分析
                  </el-button>
                </div>
                <div
                  v-for="resume in pendingResumes"
                  :key="resume.id"
                  class="pending-resume-item"
                >
                  <el-card shadow="hover">
                    <div class="resume-card-content">
                      <div class="resume-info">
                        <h4>{{ resume.name }}</h4>
                        <p class="resume-date">{{ formatDate(resume.create_time) }}</p>
                      </div>
                      <div class="resume-actions">
                        <el-button type="primary" size="small" @click="handleAnalyze(resume)">
                          分析
                        </el-button>
                        <el-button type="danger" size="small" @click="handleDelete(resume)">
                          删除
                        </el-button>
                      </div>
                    </div>
                  </el-card>
                </div>
              </div>

              <!-- 已分析简历列表 -->
              <template v-if="filteredResumes.length">
                <div class="analyzed-header" v-if="pendingResumes.length">
                  <h3>已分析简历</h3>
                </div>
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
                        <p>{{ resume.position }}</p>
                        <p class="resume-date">{{ formatDate(resume.createTime) }}</p>
                      </div>
                      <div class="resume-actions">
                        <div class="resume-score" v-if="resume.score">
                          <el-tag :type="getScoreType(resume.score)">
                            {{ resume.score }}分
                          </el-tag>
                        </div>
                        <el-button type="danger" size="small" @click.stop="handleDelete(resume)">
                          删除
                        </el-button>
                      </div>
                    </div>
                  </el-card>
                </div>
              </template>
              <el-empty v-else description="暂无简历" />
            </el-scrollbar>
          </div>
        </el-aside>
  
        <!-- 主内容区 -->
        <el-main class="app-main">
          <template v-if="selectedResume">
            <div class="main-content">
              <div class="resume-detail">
                <el-tabs v-model="activeTab">
                  <el-tab-pane label="评估结果" name="evaluation">
                    <div class="evaluation-content">
                      <div class="evaluation-header">
                        <h2>{{ selectedResume.name }} - 评估报告</h2>
                        <div class="header-actions">
                          <el-button type="success" @click="handleExport">
                            <el-icon><Download /></el-icon>导出报告
                          </el-button>
                          <el-button type="primary" @click="handleReEvaluate">
                            <el-icon><RefreshRight /></el-icon>重新评估
                          </el-button>
                          <el-button type="success" @click="handleScheduleInterview">
                            <el-icon><Calendar /></el-icon>安排面试
                          </el-button>
                          <el-button type="danger" @click="handleDeleteResume">
                            <el-icon><Delete /></el-icon>删除
                          </el-button>
                        </div>
                      </div>
                      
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
                              <el-progress
                                type="dashboard"
                                :percentage="getProgressPercentage(selectedResume.score * 10)"
                                :color="getScoreColor"
                              />
                              <div class="score-detail">
                                {{ selectedResume.score }} / 10
                                <el-tag :type="getScoreType(selectedResume.score)" class="score-tag">
                                  {{ getScoreText(selectedResume.score) }}
                                </el-tag>
                              </div>
                            </div>
                          </el-card>
                        </el-col>
                        
                        <el-col :span="12">
                          <el-card class="analysis-card">
                            <template #header>
                              <div class="card-header">
                                <span>岗位匹配度分析</span>
                                <el-tooltip content="与目标岗位要求的技能匹配程度">
                                  <el-icon><QuestionFilled /></el-icon>
                                </el-tooltip>
                              </div>
                            </template>
                            <div class="skills-content">
                              <div v-for="skill in selectedResume.skills" 
                                   :key="skill.name" 
                                   class="skill-item">
                                <div class="skill-header">
                                  <span class="skill-name">{{ skill.name }}</span>
                                  <el-tag size="small" :type="getMatchType(skill.match)">
                                    {{ skill.match }}%
                                  </el-tag>
                                </div>
                                <el-progress 
                                  :percentage="skill.match" 
                                  :color="getMatchColor"
                                />
                                <p class="skill-description">{{ skill.description }}</p>
                              </div>
                            </div>
                          </el-card>
                        </el-col>
                      </el-row>
  
                      <el-row :gutter="20" class="detail-row">
                        <el-col :span="12">
                          <el-card class="experience-card">
                            <template #header>
                              <div class="card-header">
                                <span>工作经验评估</span>
                              </div>
                            </template>
                            <div class="experience-content">
                              <el-timeline>
                                <el-timeline-item
                                  v-for="exp in selectedResume.experiences"
                                  :key="exp.id"
                                  :timestamp="exp.period"
                                  :type="getExperienceType(exp.relevance)"
                                >
                                  <h4>{{ exp.company }} - {{ exp.position }}</h4>
                                  <p class="exp-description">{{ exp.description }}</p>
                                  <div class="exp-tags">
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
                              <div class="education-level">
                                <h4>学历水平</h4>
                                <el-rate
                                  v-model="selectedResume.educationScore"
                                  :colors="educationColors"
                                  disabled
                                  show-score
                                  text-color="#ff9900"
                                />
                              </div>
                              <div class="education-match">
                                <h4>专业匹配度</h4>
                                <el-progress
                                  :percentage="selectedResume.majorMatch"
                                  :color="getMatchColor"
                                />
                              </div>
                              <div class="education-detail">
                                <el-descriptions :column="1" border>
                                  <el-descriptions-item label="最高学历">
                                    {{ selectedResume.highestEducation }}
                                  </el-descriptions-item>
                                  <el-descriptions-item label="毕业院校">
                                    {{ selectedResume.school }}
                                  </el-descriptions-item>
                                  <el-descriptions-item label="专业">
                                    {{ selectedResume.major }}
                                  </el-descriptions-item>
                                  <el-descriptions-item label="毕业时间">
                                    {{ selectedResume.graduationYear }}
                                  </el-descriptions-item>
                                </el-descriptions>
                              </div>
                            </div>
                          </el-card>
                        </el-col>
                      </el-row>
  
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
                                <li v-for="(strength, index) in selectedResume.strengths"
                                    :key="index">
                                  {{ strength }}
                                </li>
                              </ul>
                            </div>
                            <div class="weaknesses">
                              <h4>
                                <el-icon><WarningFilled /></el-icon>
                                改进建议
                              </h4>
                              <ul>
                                <li v-for="(weakness, index) in selectedResume.weaknesses"
                                    :key="index">
                                  {{ weakness }}
                                </li>
                              </ul>
                            </div>
                          </div>
                          <div class="overall-suggestion">
                            <h4>综合建议</h4>
                            <p>{{ selectedResume.suggestions }}</p>
                          </div>
                          <div class="interview-questions">
                            <h4>建议面试问题</h4>
                            <el-collapse>
                              <el-collapse-item
                                v-for="(question, index) in selectedResume.suggestedQuestions"
                                :key="index"
                                :title="question.title"
                              >
                                <p>{{ question.description }}</p>
                                <div class="question-points">
                                  <h5>考察要点：</h5>
                                  <el-tag
                                    v-for="point in question.points"
                                    :key="point"
                                    class="question-point-tag"
                                  >
                                    {{ point }}
                                  </el-tag>
                                </div>
                              </el-collapse-item>
                            </el-collapse>
                          </div>
                        </div>
                      </el-card>
                    </div>
                  </el-tab-pane>
  
                  <el-tab-pane label="简历详情" name="detail">
                    <div class="resume-content">
                      <el-descriptions :column="2" border>
                        <el-descriptions-item label="姓名">
                          {{ selectedResume.name }}
                        </el-descriptions-item>
                        <el-descriptions-item label="应聘职位">
                          {{ selectedResume.position }}
                        </el-descriptions-item>
                        <el-descriptions-item label="工作经验">
                          {{ selectedResume.experience }}
                        </el-descriptions-item>
                        <el-descriptions-item label="教育背景">
                          {{ selectedResume.education }}
                        </el-descriptions-item>
                      </el-descriptions>
                      
                      <div class="resume-actions">
                        <el-button @click="handleDownload">
                          下载原始简历
                        </el-button>
                        <el-button type="primary" @click="handleContact">
                          联系候选人
                        </el-button>
                      </div>
                    </div>
                  </el-tab-pane>
                </el-tabs>
              </div>
            </div>
          </template>
          <el-empty v-else description="请选择简历查看详情" />
        </el-main>
      </el-container>
    </el-container>
  
    <!-- 添加职位管理对话框 -->
    <el-dialog
      v-model="showPositionDialog"
      title="添加职位"
      width="600px"
      destroy-on-close
    >
      <el-form
        ref="positionFormRef"
        :model="positionForm"
        :rules="positionRules"
        label-width="100px"
      >
        <el-form-item label="职位名称" prop="name">
          <el-input v-model="positionForm.name" placeholder="请输入职位名称" />
        </el-form-item>
        <el-form-item label="职位类型" prop="type">
          <el-select v-model="positionForm.type" placeholder="请选择职位类型">
            <el-option label="全职" value="full-time" />
            <el-option label="兼职" value="part-time" />
            <el-option label="实习" value="intern" />
          </el-select>
        </el-form-item>
        <el-form-item label="学历要求" prop="education">
          <el-select v-model="positionForm.education" placeholder="请选择最低学历">
            <el-option label="大专" value="college" />
            <el-option label="本科" value="bachelor" />
            <el-option label="硕士" value="master" />
            <el-option label="博士" value="phd" />
          </el-select>
        </el-form-item>
        <el-form-item label="技能要求" prop="skills">
          <div class="skills-config">
            <div class="skills-header">
              <el-select
                v-model="selectedTemplate"
                placeholder="选择技能模板"
                class="template-select"
                @change="handleTemplateChange"
              >
                <el-option
                  v-for="template in skillTemplates"
                  :key="template.id"
                  :label="template.name"
                  :value="template.id"
                />
              </el-select>
              <el-button type="primary" @click="showTemplateDialog = true">
                <el-icon><Plus /></el-icon>保存为模板
              </el-button>
            </div>
            
            <div class="skills-categories">
              <el-tabs v-model="activeSkillTab">
                <el-tab-pane label="前端技能" name="frontend">
                  <div class="skill-group">
                    <div v-for="skill in frontendSkills" :key="skill.name" class="skill-item">
                      <div class="skill-header">
                        <el-checkbox v-model="skill.required">{{ skill.name }}</el-checkbox>
                        <div v-if="skill.required" class="skill-controls">
                          <div class="skill-level">
                            <span class="skill-label">要求等级：</span>
                            <el-rate
                              v-model="skill.level"
                              :max="3"
                              :texts="['了解', '熟练', '精通']"
                              show-text
                            />
                          </div>
                        </div>
                      </div>
                    </div>
                  </div>
                </el-tab-pane>
                
                <el-tab-pane label="后端技能" name="backend">
                  <div class="skill-group">
                    <div v-for="skill in backendSkills" :key="skill.name" class="skill-item">
                      <div class="skill-header">
                        <el-checkbox v-model="skill.required">{{ skill.name }}</el-checkbox>
                        <div v-if="skill.required" class="skill-controls">
                          <div class="skill-level">
                            <span class="skill-label">要求等级：</span>
                            <el-rate
                              v-model="skill.level"
                              :max="3"
                              :texts="['了解', '熟练', '精通']"
                              show-text
                            />
                          </div>
                        </div>
                      </div>
                    </div>
                  </div>
                </el-tab-pane>
                
                <el-tab-pane label="通用技能" name="general">
                  <div class="skill-group">
                    <div v-for="skill in generalSkills" :key="skill.name" class="skill-item">
                      <div class="skill-header">
                        <el-checkbox v-model="skill.required">{{ skill.name }}</el-checkbox>
                        <div v-if="skill.required" class="skill-controls">
                          <div class="skill-level">
                            <span class="skill-label">要求等级：</span>
                            <el-rate
                              v-model="skill.level"
                              :max="3"
                              :texts="['了解', '熟练', '精通']"
                              show-text
                            />
                          </div>
                        </div>
                      </div>
                    </div>
                  </div>
                </el-tab-pane>
                
                <el-tab-pane label="自定义技能" name="custom">
                  <div class="custom-skills">
                    <div v-for="(skill, index) in customSkills" :key="index" class="skill-item">
                      <div class="skill-header">
                        <el-input v-model="skill.name" placeholder="技能名称" class="skill-name-input" />
                        <el-rate
                          v-model="skill.level"
                          :max="3"
                          :texts="['了解', '熟练', '精通']"
                          show-text
                        />
                        <el-button type="danger" @click="removeCustomSkill(index)" circle>
                          <el-icon><Delete /></el-icon>
                        </el-button>
                      </div>
                    </div>
                    <el-button type="primary" @click="addCustomSkill" plain>
                      <el-icon><Plus /></el-icon>添加自定义技能
                    </el-button>
                  </div>
                </el-tab-pane>
              </el-tabs>
            </div>
          </div>
        </el-form-item>
        <el-form-item label="职位要求" prop="description">
          <el-input
            v-model="positionForm.description"
            type="textarea"
            :rows="4"
            placeholder="请输入职位要求（选填）"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="showPositionDialog = false">取消</el-button>
          <el-button type="primary" @click="handleAddPosition">确定</el-button>
        </span>
      </template>
    </el-dialog>
  
    <!-- 添加技能模板保存对话框 -->
    <el-dialog
      v-model="showTemplateDialog"
      title="保存技能模板"
      width="400px"
      append-to-body
    >
      <el-form
        ref="templateFormRef"
        :model="templateForm"
        :rules="templateRules"
        label-width="80px"
      >
        <el-form-item label="模板名称" prop="name">
          <el-input v-model="templateForm.name" placeholder="请输入模板名称" />
        </el-form-item>
        <el-form-item label="模板描述" prop="description">
          <el-input
            v-model="templateForm.description"
            type="textarea"
            :rows="3"
            placeholder="请输入模板描述"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="showTemplateDialog = false">取消</el-button>
          <el-button type="primary" @click="handleSaveTemplate">保存</el-button>
        </span>
      </template>
    </el-dialog>
  
    <!-- 添加初筛对话框组件 -->
    <screening-dialog
      v-model:visible="showScreeningDialog"
      @confirm="handleScreeningConfirm"
      @cancel="handleScreeningCancel"
    />
  </template>
  
  <script setup>
  import { ref, computed, onMounted } from 'vue'
  import { ElMessage, ElMessageBox } from 'element-plus'
  import { Plus, Search, UploadFilled, Download, RefreshRight, QuestionFilled, CircleCheckFilled, WarningFilled, Delete, Document, Calendar } from '@element-plus/icons-vue'
  import { formatDate } from '@/utils/format'
  import api from '@/api'
  import base from '@/api/base'
  import ScreeningDialog from '@/components/ScreeningDialog.vue'
  
  // 用户信息
  const username = ref('Admin')
  const userAvatar = ref('https://cube.elemecdn.com/0/88/03b0d39583f48206768a7534e55bcpng.png')
  
  // 初筛对话框状态
  const showScreeningDialog = ref(false)
  const currentResumeId = ref(null)
  
  // 模拟数据
  const mockResumes = [
    {
      id: 1,
      name: '张三',
      position: '前端开发工程师',
      createTime: '2024-01-10',
      score: 8.5,
      skills: [
        { name: 'Vue.js', match: 90, description: '熟练掌握 Vue.js 框架，有3年以上开发经验' },
        { name: 'React', match: 75, description: '了解 React 基础，可以进行简单开发' },
        { name: 'TypeScript', match: 85, description: '良好的 TypeScript 开发经验' },
        { name: 'Node.js', match: 70, description: '能够使用 Node.js 开发简单的后端服务' }
      ],
      experiences: [
        {
          id: 1,
          company: '腾讯科技',
          position: '高级前端工程师',
          period: '2020-01 至 2023-12',
          description: '负责腾讯文档前端开发，实现了多人协作编辑功能，提升了30%的用户体验',
          relevance: 0.9,
          keywords: ['Vue.js', '微前端', '性能优化']
        },
        {
          id: 2,
          company: '阿里巴巴',
          position: '前端开发工程师',
          period: '2018-06 至 2019-12',
          description: '参与淘宝商城移动端开发，负责购物车模块重构',
          relevance: 0.8,
          keywords: ['React', 'Redux', '移动端开发']
        }
      ],
      educationScore: 4,
      majorMatch: 85,
      highestEducation: '硕士研究生',
      school: '浙江大学',
      major: '计算机科学与技术',
      graduationYear: '2018',
      strengths: [
        '扎实的前端开发基础，特别是在 Vue.js 生态系统方面',
        '丰富的大型项目开发经验',
        '良好的团队协作能力和技术文档编写能力'
      ],
      weaknesses: [
        '后端开发经验相对较少',
        '需要加强云原生相关技术的学习',
        'DevOps 实践经验不足'
      ],
      suggestions: '候选人整体素质较高，特别是在前端开发领域有丰富的实践经验。建议在技术广度上继续拓展，尤其是在后端开发和云原生技术方面。可以考虑安排在核心业务团队。',
      suggestedQuestions: [
        {
          title: '项目架构设计',
          description: '请详细描述一下你在腾讯文档项目中的架构设计，特别是多人协作编辑功能的实现方案。',
          points: ['技术选型', '架构设计能力', '问题解决能力']
        },
        {
          title: '性能优化经验',
          description: '你在之前的项目中做过哪些性能优化？具体的优化指标是什么？',
          points: ['性能优化', '技术深度', '实践经验']
        }
      ]
    },
    {
      id: 2,
      name: '李四',
      position: '全栈开发工程师',
      createTime: '2024-01-09',
      score: 7.5,
      skills: [
        { name: 'Python', match: 85, description: '熟练掌握 Python 开发，有 Django 项目经验' },
        { name: 'Vue.js', match: 70, description: '能够使用 Vue.js 开发前端应用' },
        { name: 'MySQL', match: 80, description: '具有良好的数据库设计和优化能力' }
      ],
      experiences: [
        {
          id: 1,
          company: '字节跳动',
          position: '后端开发工程师',
          period: '2019-03 至 2023-12',
          description: '负责抖音后端服务开发，实现了视频推荐算法优化',
          relevance: 0.85,
          keywords: ['Python', '微服务', '数据库优化']
        }
      ],
      educationScore: 3,
      majorMatch: 75,
      highestEducation: '本科',
      school: '华东师范大学',
      major: '软件工程',
      graduationYear: '2019',
      strengths: [
        '全栈开发能力，前后端都有实践经验',
        '良好的算法基础和系统设计能力',
        '出色的问题分析和解决能力'
      ],
      weaknesses: [
        '前端框架使用经验需要提升',
        '缺乏大型项目架构经验',
        '团队管理经验较少'
      ],
      suggestions: '候选人技术栈全面，特别适合初创团队或需要全栈开发的岗位。建议继续加强前端技术的学习，以提升全栈开发的综合能力。',
      suggestedQuestions: [
        {
          title: '系统设计能力',
          description: '请描述一个你设计的高并发系统，包括架构设计和性能优化方案。',
          points: ['系统设计', '性能优化', '问题解决']
        }
      ]
    }
  ]
  
  // 简历列表相关
  const searchQuery = ref('')
  const resumes = ref([])
  const pendingResumes = ref([])  // 未分析的简历列表
  const selectedResumeId = ref(null)
  const activeTab = ref('evaluation')
  
  // 计算属性
  const filteredResumes = computed(() => {
    if (!searchQuery.value) return resumes.value
    const query = searchQuery.value.toLowerCase()
    return resumes.value.filter(resume => 
      resume.name.toLowerCase().includes(query) ||
      resume.position.toLowerCase().includes(query)
    )
  })
  
  const selectedResume = computed(() => 
    resumes.value.find(r => r.id === selectedResumeId.value)
  )
  
  // 评分颜色计算
  const getScoreType = (score) => {
    if (score < 6) return 'danger'
    if (score < 8) return 'warning'
    return 'success'
  }
  
  const getScoreColor = (percentage) => {
    if (percentage < 60) return '#F56C6C'
    if (percentage < 80) return '#E6A23C'
    return '#67C23A'
  }
  
  const getMatchColor = (percentage) => {
    if (percentage < 50) return '#F56C6C'
    if (percentage < 75) return '#E6A23C'
    return '#67C23A'
  }
  
  // 事件处理
  const handleUserCommand = (command) => {
    switch (command) {
      case 'logout':
        ElMessage.success('已退出登录')
        break
      case 'profile':
        // 处理个人信息
        break
      case 'settings':
        // 处理设置
        break
    }
  }
  
  const handleResumeSelect = (resume) => {
    selectedResumeId.value = resume.id
  }
  
  const handleReEvaluate = () => {
    if (!selectedResume.value) return
    // 重新评估逻辑
  }
  
  const handleDownload = async (resume) => {
    if (!resume) return
    try {
      const response = await api.downloadResume(resume.id)
      // 处理文件下载
      const url = window.URL.createObjectURL(new Blob([response.data]))
      const link = document.createElement('a')
      link.href = url
      link.setAttribute('download', resume.name)
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)
    } catch (error) {
      console.error('下载失败:', error)
      ElMessage.error('下载失败，请重试')
    }
  }
  
  const handleContact = () => {
    if (!selectedResume.value) return
    // 联系候选人逻辑
  }
  
  // 获取简历列表
  const fetchResumeList = async () => {
    try {
      const response = await api.getResumeList()
      if (response.data.status === 200) {
        // 分离已分析和未分析的简历
        const allResumes = response.data.data
        pendingResumes.value = allResumes.filter(resume => resume.status === 'pending')
        resumes.value = allResumes.filter(resume => resume.status !== 'pending').map(resume => ({
          id: resume.id,
          name: resume.name,
          position: '待分析',
          createTime: resume.create_time,
          status: resume.status,
          file_type: resume.file_type,
          file_size: resume.file_size
        }))
      } else {
        ElMessage.error('获取简历列表失败')
      }
    } catch (error) {
      console.error('获取简历列表失败:', error)
      ElMessage.error('获取简历列表失败，请重试')
    }
  }
  
  // 生命周期钩子
  onMounted(() => {
    fetchResumeList()
  })
  
  // 评分相关方法
  const getScoreText = (score) => {
    if (score < 6) return '不推荐'
    if (score < 8) return '可考虑'
    return '推荐'
  }
  
  const getMatchType = (match) => {
    if (match < 50) return 'danger'
    if (match < 75) return 'warning'
    return 'success'
  }
  
  const getExperienceType = (relevance) => {
    if (relevance < 0.3) return 'info'
    if (relevance < 0.6) return 'warning'
    return 'success'
  }
  
  // 教育背景评分颜色
  const educationColors = ['#F56C6C', '#E6A23C', '#67C23A']
  
  // 导出报告
  const handleExport = () => {
    if (!selectedResume.value) return
    ElMessage.success('报告导出中...')
    // 导出逻辑
  }
  
  // 职位相关数据
  const positions = ref([])  // 初始化为空数组
  const selectedPosition = ref(null)  // 初始值改为 null
  const showPositionDialog = ref(false)
  const positionFormRef = ref(null)  // 添加表单引用
  
  // 职位表单数据
  const positionForm = ref({
    name: '',
    type: 'full-time',
    education: 'bachelor',
    description: ''
  })
  
  // 表单验证规则
  const positionRules = {
    name: [{ required: true, message: '请输入职位名称', trigger: 'blur' }],
    type: [{ required: true, message: '请选择职位类型', trigger: 'change' }],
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
  
  // 常用技能列表
  const commonSkills = [
    'Vue.js',
    'React',
    'Angular',
    'TypeScript',
    'JavaScript',
    'Python',
    'Java',
    'C++',
    'MySQL',
    'MongoDB',
    'Redis',
    'Docker',
    'Kubernetes',
    'Git'
  ]
  
  // 处理职位变更
  const handlePositionChange = (positionId) => {
    if (!positionId) {
      // 如果没有选中职位，显示所有简历
      resumes.value = mockResumes
      return
    }
    // 根据选中的职位过滤简历列表
    const position = positions.value.find(p => p.id === positionId)
    if (position) {
      // 这里应该调用API获取该职位下的简历列表
      // 暂时使用模拟数据
      resumes.value = mockResumes.filter(resume => 
        resume.position === position.name
      )
    }
  }
  
  // 添加新职位
  const handleAddPosition = async () => {
    console.log('开始添加职位')
    // 检查 token
    const token = sessionStorage.getItem("token")
    console.log('当前token:', token)
    
    if (!positionFormRef.value) {
      console.error('表单引用不存在')
      return
    }

    try {
      // 表单验证
      await positionFormRef.value.validate()
      console.log('表单验证通过')
      
      // 获取选中的技能
      const selectedSkills = [
        ...frontendSkills.value.filter(s => s.required),
        ...backendSkills.value.filter(s => s.required),
        ...generalSkills.value.filter(s => s.required),
        ...customSkills.value.filter(s => s.name.trim() !== '')
      ].map(s => ({
        name: s.name,
        level: s.level
      }))

      console.log('选中的技能:', selectedSkills)

      if (selectedSkills.length === 0) {
        ElMessage.warning('请至少选择一项技能要求')
        return
      }

      // 显示加载状态
      const loading = ElLoading.service({
        lock: true,
        text: '正在添加职位...',
        background: 'rgba(0, 0, 0, 0.7)'
      })
      
      try {
        // 准备请求数据
        const positionData = {
          name: positionForm.value.name,
          type: positionForm.value.type,
          education: positionForm.value.education,
          description: positionForm.value.description,
          skills: selectedSkills
        }

        console.log('提交的数据:', positionData)

        // 调用API
        const res = await api.createPosition(positionData)
        console.log('API响应:', res)
        
        if (res.data.code === 200) {
          ElMessage.success('职位添加成功')
          // 关闭对话框
          showPositionDialog.value = false
          
          // 重置表单
          positionForm.value = {
            name: '',
            type: 'full-time',
            education: 'bachelor',
            description: ''
          }
          
          // 重置技能选择
          resetSkills()
          
          // 刷新职位列表
          await fetchPositionList()
        } else {
          ElMessage.error(res.data.message || '添加失败')
        }
      } catch (error) {
        console.error('添加职位失败:', error)
        ElMessage.error(error.response?.data?.message || '添加失败，请重试')
      } finally {
        // 关闭加载提示
        loading.close()
      }
    } catch (error) {
      console.error('表单验证失败:', error)
    }
  }
  
  // 重置技能选择
  const resetSkills = () => {
    frontendSkills.value.forEach(skill => {
      skill.required = false
      skill.level = 2
    })
    backendSkills.value.forEach(skill => {
      skill.required = false
      skill.level = 2
    })
    generalSkills.value.forEach(skill => {
      skill.required = false
      skill.level = 2
    })
    customSkills.value = []
    selectedTemplate.value = ''
  }
  
  // 获取职位列表
  const fetchPositionList = async () => {
    try {
      const res = await api.getPositions()
      if (res.data.code === 200) {
        positions.value = res.data.data
      } else {
        ElMessage.error(res.data.message || '获取职位列表失败')
      }
    } catch (error) {
      console.error('获取职位列表失败:', error)
      ElMessage.error('获取职位列表失败，请重试')
    }
  }
  
  // 在组件挂载时获取职位列表
  onMounted(() => {
    fetchPositionList()
  })
  
  // 技能相关数据
  const activeSkillTab = ref('frontend')
  const selectedTemplate = ref('')
  const showTemplateDialog = ref(false)
  
  // 权重颜色配置
  const weightColors = ['#909399', '#E6A23C', '#F56C6C']
  
  const frontendSkills = ref([
    { name: 'Vue.js', required: false, level: 2 },
    { name: 'React', required: false, level: 2 },
    { name: 'TypeScript', required: false, level: 2 },
    { name: 'CSS/SCSS', required: false, level: 2 },
    { name: 'Webpack', required: false, level: 2 },
    { name: '微前端', required: false, level: 2 },
    { name: '前端性能优化', required: false, level: 2 },
    { name: '移动端开发', required: false, level: 2 }
  ])
  
  const backendSkills = ref([
    { name: 'Python', required: false, level: 2 },
    { name: 'Java', required: false, level: 2 },
    { name: 'Node.js', required: false, level: 2 },
    { name: 'MySQL', required: false, level: 2 },
    { name: 'Redis', required: false, level: 2 },
    { name: 'MongoDB', required: false, level: 2 },
    { name: '微服务', required: false, level: 2 },
    { name: 'Docker', required: false, level: 2 }
  ])
  
  const generalSkills = ref([
    { name: 'Git', required: false, level: 2 },
    { name: '敏捷开发', required: false, level: 2 },
    { name: '代码评审', required: false, level: 2 },
    { name: '技术文档', required: false, level: 2 },
    { name: '问题解决', required: false, level: 2 },
    { name: '团队协作', required: false, level: 2 }
  ])
  
  const customSkills = ref([])
  
  const skillTemplates = ref([
    {
      id: 1,
      name: '初级前端开发',
      description: '适用于1-3年经验的前端开发岗位',
      skills: [
        { name: 'Vue.js', level: 2 },
        { name: 'CSS/SCSS', level: 2 },
        { name: 'TypeScript', level: 1 }
      ]
    },
    {
      id: 2,
      name: '高级前端开发',
      description: '适用于3年以上经验的前端开发岗位',
      skills: [
        { name: 'Vue.js', level: 3 },
        { name: '前端性能优化', level: 3 },
        { name: '微前端', level: 2 }
      ]
    }
  ])
  
  const templateForm = ref({
    name: '',
    description: ''
  })
  
  const templateRules = {
    name: [{ required: true, message: '请输入模板名称', trigger: 'blur' }],
    description: [{ required: true, message: '请输入模板描述', trigger: 'blur' }]
  }
  
  // 添加自定义技能
  const addCustomSkill = () => {
    customSkills.value.push({
      name: '',
      required: true,
      level: 2
    })
  }
  
  // 删除自定义技能
  const removeCustomSkill = (index) => {
    customSkills.value.splice(index, 1)
  }
  
  // 处理模板变更
  const handleTemplateChange = (templateId) => {
    const template = skillTemplates.value.find(t => t.id === templateId)
    if (template) {
      // 重置所有技能
      frontendSkills.value.forEach(skill => {
        skill.required = false
        skill.level = 2
      })
      backendSkills.value.forEach(skill => {
        skill.required = false
        skill.level = 2
      })
      generalSkills.value.forEach(skill => {
        skill.required = false
        skill.level = 2
      })
      customSkills.value = []
  
      // 应用模板中的技能设置
      template.skills.forEach(templateSkill => {
        const allSkills = [...frontendSkills.value, ...backendSkills.value, ...generalSkills.value]
        const skill = allSkills.find(s => s.name === templateSkill.name)
        if (skill) {
          skill.required = true
          skill.level = templateSkill.level
        }
      })
    }
  }
  
  // 保存技能模板
  const templateFormRef = ref(null)
  const handleSaveTemplate = async () => {
    try {
      await templateFormRef.value.validate()
      
      // 收集所有已选择的技能
      const selectedSkills = [
        ...frontendSkills.value.filter(s => s.required),
        ...backendSkills.value.filter(s => s.required),
        ...generalSkills.value.filter(s => s.required),
        ...customSkills.value.filter(s => s.name.trim() !== '')
      ].map(s => ({
        name: s.name,
        level: s.level
      }))
  
      const newTemplate = {
        id: skillTemplates.value.length + 1,
        name: templateForm.value.name,
        description: templateForm.value.description,
        skills: selectedSkills
      }
  
      skillTemplates.value.push(newTemplate)
      ElMessage.success('模板保存成功')
      showTemplateDialog.value = false
      
      // 重置表单
      templateForm.value = {
        name: '',
        description: ''
      }
    } catch (error) {
      console.error('表单验证失败:', error)
    }
  }
  
  // 获取所有选中的技能
  const getSelectedSkills = () => {
    const selectedSkills = [
      ...frontendSkills.value.filter(s => s.required),
      ...backendSkills.value.filter(s => s.required),
      ...generalSkills.value.filter(s => s.required),
      ...customSkills.value.filter(s => s.name.trim() !== '')
    ].map(s => ({
      name: s.name,
      level: s.level
    }))
    return selectedSkills
  }
  
  // 获取权重类型
  const getWeightType = (weight) => {
    if (weight === 1) return 'info'
    if (weight === 2) return 'warning'
    return 'danger'
  }
  
  // 分析单个简历
  const handleAnalyze = async (resume) => {
    currentResumeId.value = resume.id
    showScreeningDialog.value = true
  }
  
  // 处理初筛对话框确认
  const handleScreeningConfirm = async (requirements) => {
    try {
      ElMessage.info('正在进行初筛分析...')
      const response = await api.screenResume(currentResumeId.value, requirements)
      
      if (response.data.status === 200) {
        const screeningResult = response.data.data  // 直接使用返回的数据，不需要再次解析
        if (screeningResult.passed) {
          ElMessage.success('初筛通过，正在进行详细分析...')
          // 继续进行详细分析
          await evaluateResume(currentResumeId.value)
        } else {
          ElMessage.warning({
            message: `初筛未通过：${screeningResult.overall_reason || '不符合要求'}`,
            duration: 5000
          })
        }
      } else {
        ElMessage.error(response.data.msg || '初筛失败')
      }
    } catch (error) {
      console.error('初筛失败:', error)
      const errorMsg = error.response?.data?.msg || error.message || '初筛过程出错'
      ElMessage.error(errorMsg)
    } finally {
      showScreeningDialog.value = false
    }
  }
  
  // 处理初筛对话框取消
  const handleScreeningCancel = () => {
    showScreeningDialog.value = false
  }
  
  // 分析所有未处理的简历
  const handleAnalyzeAll = async () => {
    try {
      const loading = ElLoading.service({
        text: '正在分析所有简历...'
      })
      
      // 串行处理所有简历
      for (const resume of pendingResumes.value) {
        await handleAnalyze(resume)
      }
      
      loading.close()
      ElMessage.success('所有简历分析完成')
    } catch (error) {
      ElMessage.error('批量分析失败，请重试')
    }
  }
  
  // 计算进度百分比
  const getProgressPercentage = (score) => {
    if (!score || isNaN(score)) return 0
    return Math.min(Math.max(Math.round(score * 10), 0), 100)
  }
  
  // 修改删除方法
  const handleDelete = async (resume) => {
    try {
      await ElMessageBox.confirm(
        `确定要删除简历"${resume.name}"吗？`,
        '提示',
        {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning'
        }
      )
      
      const response = await fetch(`http://127.0.0.1:5000/resume/${resume.id}`, {
        method: 'DELETE',
        headers: {
          'Content-Type': 'application/json'
        }
      })
      
      const data = await response.json()
      
      if (data.status === 200) {
        ElMessage.success('删除成功')
        
        // 更新页面上的简历列表
        if (pendingResumes.value) {
          pendingResumes.value = pendingResumes.value.filter(r => r.id !== resume.id)
        }
        
        // 更新已分析的简历列表
        if (mockResumes) {
          const index = mockResumes.findIndex(r => r.id === resume.id)
          if (index !== -1) {
            mockResumes.splice(index, 1)
          }
        }
        
        // 如果删除的是当前选中的简历，清空选中状态
        if (selectedResumeId.value === resume.id) {
          selectedResumeId.value = null
          selectedResume.value = null
        }
        
        // 刷新简历列表
        await fetchResumeList()
        
      } else {
        ElMessage.error(data.msg || '删除失败')
      }
    } catch (error) {
      if (error !== 'cancel') {  // 忽略取消操作的错误
        console.error('删除简历失败:', error)
        ElMessage.error('删除失败，请重试')
      }
    }
  }
  </script>
  
  <style scoped>
  .app-container {
    height: 100vh;
    background-color: #f5f7fa;
  }
  
  .app-header {
    background-color: #fff;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 0 20px;
  }
  
  .app-title {
    margin: 0;
    font-size: 20px;
    color: #303133;
  }
  
  .user-profile {
    display: flex;
    align-items: center;
    cursor: pointer;
  }
  
  .username {
    margin-left: 8px;
    font-size: 14px;
    color: #606266;
  }
  
  .main-container {
    height: calc(100vh - 60px);
  }
  
  .app-aside {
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
  
  .resume-info p {
    margin: 0;
    font-size: 14px;
    color: #606266;
  }
  
  .resume-date {
    font-size: 12px;
    color: #909399;
  }
  
  .app-main {
    padding: 20px;
    background-color: #f5f7fa;
  }
  
  .main-content {
    background-color: #fff;
    border-radius: 4px;
    padding: 20px;
  }
  
  .evaluation-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 20px;
  }
  
  .score-card,
  .analysis-card,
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
    font-size: 20px;
    font-weight: bold;
    color: #303133;
  }
  
  .skills-content {
    padding: 10px;
  }
  
  .skill-item {
    margin-bottom: 16px;
  }
  
  .suggestion-content {
    padding: 20px;
    line-height: 1.6;
    color: #606266;
  }
  
  .resume-actions {
    margin-top: 20px;
    display: flex;
    justify-content: flex-end;
    gap: 16px;
  }
  
  .upload-area {
    width: 100%;
  }
  
  .header-actions {
    display: flex;
    gap: 12px;
  }
  
  .card-header {
    display: flex;
    align-items: center;
    gap: 8px;
  }
  
  .score-tag {
    margin-left: 8px;
  }
  
  .skill-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 8px;
  }
  
  .skill-name {
    font-weight: 500;
  }
  
  .skill-description {
    margin-top: 4px;
    font-size: 12px;
    color: #606266;
  }
  
  .detail-row {
    margin-top: 20px;
  }
  
  .experience-content {
    padding: 16px;
  }
  
  .exp-description {
    color: #606266;
    margin: 8px 0;
  }
  
  .exp-tags {
    display: flex;
    gap: 8px;
    flex-wrap: wrap;
  }
  
  .exp-tag {
    margin: 0;
  }
  
  .education-content {
    padding: 20px;
  }
  
  .education-level,
  .education-match {
    margin-bottom: 24px;
  }
  
  .education-level h4,
  .education-match h4 {
    margin: 0 0 12px;
    color: #303133;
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
  }
  
  .overall-suggestion {
    margin-bottom: 24px;
  }
  
  .overall-suggestion h4 {
    margin: 0 0 12px;
    color: #303133;
  }
  
  .interview-questions h4 {
    margin: 0 0 16px;
    color: #303133;
  }
  
  .question-points {
    margin-top: 12px;
  }
  
  .question-points h5 {
    margin: 0 0 8px;
    font-size: 14px;
    color: #606266;
  }
  
  .question-point-tag {
    margin: 0 8px 8px 0;
  }
  
  .position-filter {
    display: flex;
    gap: 8px;
    margin-bottom: 16px;
  }
  
  .position-select {
    flex: 1;
  }
  
  .position-option {
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
  
  .experience-unit {
    margin-left: 8px;
  }
  
  .dialog-footer {
    display: flex;
    justify-content: flex-end;
    gap: 12px;
  }
  
  .skills-config {
    border: 1px solid #dcdfe6;
    border-radius: 4px;
    padding: 16px;
  }
  
  .skills-header {
    display: flex;
    gap: 12px;
    margin-bottom: 16px;
  }
  
  .template-select {
    flex: 1;
  }
  
  .skill-group {
    display: flex;
    flex-direction: column;
    gap: 16px;
  }
  
  .skill-item {
    border: 1px solid #ebeef5;
    border-radius: 4px;
    padding: 12px;
    background-color: #fafafa;
  }
  
  .skill-header {
    display: flex;
    align-items: center;
    gap: 16px;
    margin-bottom: 8px;
  }
  
  .skill-name-input {
    width: 200px;
  }
  
  .custom-skills {
    display: flex;
    flex-direction: column;
    gap: 16px;
  }
  
  .skill-controls {
    display: flex;
    flex-direction: column;
    gap: 8px;
    flex: 1;
  }
  
  .skill-level,
  .skill-weight {
    display: flex;
    align-items: center;
    gap: 8px;
  }
  
  .skill-label {
    min-width: 70px;
    color: #606266;
    font-size: 14px;
  }
  
  .skill-details {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }
  
  .skill-tips {
    display: flex;
    align-items: center;
    gap: 8px;
  }
  
  .tip-icon {
    color: #909399;
    cursor: help;
  }
  
  .pending-resumes {
    margin-bottom: 20px;
    padding: 10px;
    background-color: #f8f9fa;
    border-radius: 4px;
  }
  
  .pending-header, .analyzed-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 10px;
    padding: 0 10px;
  }
  
  .pending-header h3, .analyzed-header h3 {
    margin: 0;
    font-size: 16px;
    color: #606266;
  }
  
  .pending-resume-item {
    margin-bottom: 10px;
  }
  
  .pending-resume-item .resume-card-content {
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
  
  .pending-resume-item .resume-info h4 {
    margin: 0 0 5px 0;
    font-size: 14px;
  }
  
  .pending-resume-item .resume-date {
    margin: 0;
    font-size: 12px;
    color: #909399;
  }
  
  .header-left {
    display: flex;
    align-items: center;
    gap: 20px;
  }
  
  .nav-menu {
    margin-left: 20px;
  }
  
  /* 添加删除按钮的悬停效果 */
  .el-button--danger:hover {
    opacity: 0.9;
  }
  
  /* 确保点击删除按钮时不会触发卡片的点击事件 */
  .resume-actions .el-button {
    z-index: 1;
  }
  </style>
  
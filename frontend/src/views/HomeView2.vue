<template>
    <el-container class="app-container">
      <!-- 顶部导航 -->
      <el-header class="app-header">
        <div class="header-left">
          <h1 class="app-title">邮聘</h1>
          <div class="nav-menu">
            <el-button 
              type="primary"
              @click="$router.push('/screening')"
            >
              <el-icon><Document /></el-icon>简历初筛
            </el-button>
            <el-button type="primary" @click="$router.push('/evaluation')">
              <el-icon><Document /></el-icon>简历评估
            </el-button>
            <el-button type="primary" @click="$router.push('/schedule')">
              <el-icon><Calendar /></el-icon>日程管理
            </el-button>
            <el-button type="primary" @click="$router.push('/interview')">
              <el-icon><VideoCamera /></el-icon>面试辅助
            </el-button>
            <el-button type="primary" @click="$router.push('/decision')">
              <el-icon><Setting /></el-icon>智能决策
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
              <!-- 已评估简历列表 -->
              <template v-if="filteredResumes.length">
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
              <el-empty v-else description="暂无已评估的简历" />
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
                              </div>
                            </template>
                            <div class="score-content">
                              <div class="score-visualization">
                                <el-progress
                                  type="dashboard"
                                  :percentage="selectedResume.score * 10"
                                  :color="getScoreColor"
                                  :width="140"
                                  :stroke-width="12"
                                />
                                <div class="score-detail">
                                  <div class="score-value">{{ selectedResume.score }} <span class="score-max">/ 10</span></div>
                                  <div class="score-evaluation">
                                    <el-tag :type="getScoreType(selectedResume.score)" class="score-tag">
                                      {{ getScoreText(selectedResume.score) }}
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
                                  <h3>{{ selectedResume.position }}</h3>
                                  <el-tag type="info" effect="plain" class="position-type">
                                    {{ getPositionType(selectedResume.positionType || '全职') }}
                                  </el-tag>
                                </div>
                                <div class="position-match">
                                  <div class="match-label">岗位匹配度</div>
                                  <div class="match-value">
                                    <span class="match-percent">{{ getPositionMatch(selectedResume) }}%</span>
                                    <el-progress 
                                      :percentage="getPositionMatch(selectedResume)" 
                                      :color="getMatchColor"
                                      :stroke-width="8"
                                      class="match-progress"
                                    />
                                  </div>
                                </div>
                              </div>
                              <div class="position-template">
                                <div class="template-label">选择的职位模板</div>
                                <div class="template-value">
                                  <el-tag type="success" effect="light" class="template-tag">
                                    {{ selectedResume.positionTemplate || getDefaultTemplate(selectedResume) }}
                                  </el-tag>
                                </div>
                              </div>
                            </div>
                          </el-card>
                        </el-col>
                      </el-row>
                      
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
  import { Plus, Search, UploadFilled, Download, RefreshRight, QuestionFilled, CircleCheckFilled, WarningFilled, Delete, Document, Calendar, VideoCamera, Setting, User, School, Location } from '@element-plus/icons-vue'
  import { formatDate } from '@/utils/format'
  import api from '@/api'
  import base from '@/api/base'
  import { useRouter } from 'vue-router'
  import { useRoute } from 'vue-router'
  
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
    },
    {
      id: 3,
      name: '王五',
      position: '人工智能工程师',
      createTime: '2024-02-05',
      score: 9.2,
      skills: [
        { name: 'Python', match: 95, description: '精通Python编程，尤其在数据处理和机器学习领域' },
        { name: 'TensorFlow', match: 92, description: '熟练使用TensorFlow框架构建各类深度学习模型' },
        { name: 'PyTorch', match: 88, description: '熟悉PyTorch框架，能够实现复杂的神经网络结构' },
        { name: '自然语言处理', match: 90, description: '在NLP领域有深入研究，熟悉最新的预训练模型和技术' },
        { name: '计算机视觉', match: 85, description: '了解计算机视觉的基本算法，有一定的项目经验' }
      ],
      experiences: [
        {
          id: 1,
          company: '百度智能云',
          position: '高级AI研发工程师',
          period: '2021-03 至 2024-01',
          description: '负责百度大模型核心算法优化，提升了模型效率和准确性，参与设计了多个大规模自然语言处理系统',
          relevance: 0.95,
          keywords: ['大语言模型', 'AI算法', '自然语言处理', '模型优化']
        },
        {
          id: 2,
          company: '华为研究所',
          position: '机器学习工程师',
          period: '2019-07 至 2021-02',
          description: '参与开发端侧AI算法，实现了轻量级模型在手机设备上的部署，优化了用户体验',
          relevance: 0.88,
          keywords: ['轻量级模型', '模型部署', '端侧AI', '性能优化']
        }
      ],
      educationScore: 5,
      majorMatch: 95,
      highestEducation: '博士研究生',
      school: '清华大学',
      major: '人工智能与模式识别',
      graduationYear: '2019',
      strengths: [
        '深厚的机器学习和人工智能理论基础',
        '丰富的大规模AI系统开发和优化经验',
        '优秀的算法设计和实现能力',
        '良好的科研能力，在顶级会议发表过多篇论文'
      ],
      weaknesses: [
        '产品思维有待提升，有时过于关注技术而忽略用户需求',
        '团队管理经验较少，领导力有待提高',
        '对商业化和实际应用场景的理解需要加强'
      ],
      suggestions: '候选人具有极强的技术背景和算法能力，特别适合研发型岗位。建议安排在核心算法团队，可以发挥其在大模型和智能系统方面的专长。同时，应加强其产品思维的培养，提升技术转化能力。',
      suggestedQuestions: [
        {
          title: '大模型优化经验',
          description: '请详细描述你在百度参与的大语言模型优化工作，包括具体的技术方案和取得的效果。',
          points: ['算法理解', '优化能力', '问题解决']
        },
        {
          title: 'AI系统架构设计',
          description: '你如何设计一个大规模、高可用的AI推理系统？请从系统架构、性能优化等角度进行阐述。',
          points: ['系统设计', '架构能力', '工程实践']
        },
        {
          title: '研究成果转化',
          description: '你如何将前沿的研究成果转化为实际可用的产品？请分享一个具体的案例。',
          points: ['技术转化', '实用性思考', '落地能力']
        }
      ]
    },
    // 添加第四个简历数据
    {
      id: 4,
      name: '赵六',
      position: '后端开发工程师',
      createTime: '2024-03-01',
      score: 8.8,
      skills: [
        { name: 'Java', match: 92, description: '精通Java开发，熟悉Spring全家桶和微服务架构' },
        { name: 'MySQL', match: 88, description: '深入理解MySQL索引优化和查询性能调优' },
        { name: 'Redis', match: 85, description: '熟练使用Redis进行缓存设计和分布式锁实现' },
        { name: 'Kafka', match: 82, description: '了解消息队列原理，有Kafka实际应用经验' },
        { name: 'Docker', match: 75, description: '能够使用Docker进行容器化部署' }
      ],
      experiences: [
        {
          id: 1,
          company: '京东科技',
          position: '资深后端工程师',
          period: '2020-04 至 2024-02',
          description: '负责订单系统核心模块开发，优化了高并发场景下的系统性能，订单处理能力提升50%',
          relevance: 0.92,
          keywords: ['Java', '微服务', '高并发', '性能优化']
        },
        {
          id: 2,
          company: '网易游戏',
          position: '服务端开发工程师',
          period: '2018-06 至 2020-03',
          description: '参与多款游戏的后端服务开发，实现了实时对战和排行榜等功能',
          relevance: 0.85,
          keywords: ['Java', '游戏服务器', '实时通信']
        }
      ],
      educationScore: 4,
      majorMatch: 90,
      highestEducation: '硕士研究生',
      school: '上海交通大学',
      major: '软件工程',
      graduationYear: '2018',
      strengths: [
        '扎实的Java后端开发技术栈',
        '丰富的高并发系统设计经验',
        '良好的问题排查和性能调优能力',
        '清晰的系统架构设计思维'
      ],
      weaknesses: [
        '前端技术了解较少',
        '大数据处理经验不足',
        '云原生相关技术需要提升'
      ],
      suggestions: '候选人在后端开发领域有丰富经验，特别是在高并发系统设计方面表现突出。建议安排在核心交易系统团队，同时鼓励其拓展云原生和微服务治理相关知识，以提升整体架构能力。',
      suggestedQuestions: [
        {
          title: '高并发系统设计',
          description: '请详细描述你在京东如何设计高并发订单系统，包括架构设计、数据库设计和性能优化手段。',
          points: ['系统设计', '数据库优化', '高并发处理']
        },
        {
          title: '分布式事务处理',
          description: '你在处理分布式事务时采用了哪些方案？请结合实际案例说明。',
          points: ['分布式理论', '事务一致性', '实践经验']
        }
      ]
    },
    // 添加第五个简历数据
    {
      id: 5,
      name: '钱七',
      position: '前端开发工程师',
      createTime: '2024-02-18',
      score: 7.2,
      skills: [
        { name: 'React', match: 88, description: '熟练掌握React及其生态系统，包括Redux和React Router' },
        { name: 'JavaScript', match: 85, description: '深入理解JavaScript语言特性和ES6+新特性' },
        { name: 'CSS/SCSS', match: 90, description: '精通CSS布局和动画，能够实现复杂的界面效果' },
        { name: 'webpack', match: 75, description: '了解webpack配置和前端工程化实践' },
        { name: '小程序开发', match: 82, description: '有微信小程序和支付宝小程序开发经验' }
      ],
      experiences: [
        {
          id: 1,
          company: '美团外卖',
          position: '前端开发工程师',
          period: '2021-02 至 2024-01',
          description: '负责美团外卖商家端Web应用开发，实现了订单管理和数据分析等核心功能',
          relevance: 0.88,
          keywords: ['React', 'Redux', '数据可视化']
        },
        {
          id: 2,
          company: '滴滴出行',
          position: '初级前端工程师',
          period: '2019-07 至 2021-01',
          description: '参与滴滴司机端小程序开发，负责订单流程和地图导航相关功能',
          relevance: 0.80,
          keywords: ['小程序', 'JavaScript', '地图API']
        }
      ],
      educationScore: 3,
      majorMatch: 75,
      highestEducation: '本科',
      school: '武汉大学',
      major: '计算机科学与技术',
      graduationYear: '2019',
      strengths: [
        '良好的前端开发基础，尤其在React技术栈方面',
        '出色的CSS布局和样式实现能力',
        '对用户体验和交互设计有较强理解'
      ],
      weaknesses: [
        '前端工程化经验不足',
        '性能优化意识有待提高',
        '缺乏大型前端项目架构经验'
      ],
      suggestions: '候选人前端基础扎实，但在工程化和性能优化方面需要提升。建议安排在产品团队，并着重培养其前端架构设计能力和工程化实践经验。',
      suggestedQuestions: [
        {
          title: 'React组件设计',
          description: '请谈谈你对React组件设计的理解，如何设计可复用的组件？',
          points: ['组件设计', '代码复用', '前端架构']
        },
        {
          title: '前端性能优化',
          description: '你在美团项目中做过哪些前端性能优化？效果如何？',
          points: ['性能优化', '用户体验', '技术实践']
        }
      ]
    },
    // 添加第六个简历数据
    {
      id: 6,
      name: '孙八',
      position: 'DevOps工程师',
      createTime: '2024-01-25',
      score: 8.0,
      skills: [
        { name: 'Kubernetes', match: 90, description: '熟练掌握Kubernetes集群管理和应用部署' },
        { name: 'Docker', match: 92, description: '精通Docker容器化技术和最佳实践' },
        { name: 'Jenkins', match: 85, description: '熟悉Jenkins CI/CD流程设计和Pipeline编写' },
        { name: 'Ansible', match: 82, description: '能够使用Ansible进行自动化配置管理' },
        { name: 'Prometheus', match: 80, description: '了解Prometheus监控系统的搭建和使用' },
        { name: 'Python', match: 78, description: '熟悉Python编程，能够开发运维自动化工具' }
      ],
      experiences: [
        {
          id: 1,
          company: '小米科技',
          position: 'DevOps工程师',
          period: '2021-01 至 2024-01',
          description: '负责小米云服务基础设施的CI/CD流程优化，构建了完整的云原生交付平台，将部署时间缩短80%',
          relevance: 0.92,
          keywords: ['Kubernetes', 'CI/CD', '自动化部署', '云原生']
        },
        {
          id: 2,
          company: '新浪微博',
          position: '运维工程师',
          period: '2018-05 至 2020-12',
          description: '参与微博核心服务的容器化改造，设计并实现了基于Docker的自动化部署系统',
          relevance: 0.85,
          keywords: ['Docker', '自动化运维', '容器化']
        }
      ],
      educationScore: 3,
      majorMatch: 80,
      highestEducation: '本科',
      school: '哈尔滨工业大学',
      major: '网络工程',
      graduationYear: '2018',
      strengths: [
        '丰富的云原生技术栈实践经验',
        '出色的自动化系统设计和实现能力',
        '良好的问题排查和故障处理能力',
        '对系统性能和可靠性有深入理解'
      ],
      weaknesses: [
        '安全领域知识有待加强',
        '大规模分布式系统经验不足',
        '对业务理解不够深入'
      ],
      suggestions: '候选人在DevOps和云原生领域有扎实经验，尤其擅长CI/CD流程设计和容器化部署。建议安排在基础设施团队，同时加强其在云安全和大规模系统管理方面的培训。',
      suggestedQuestions: [
        {
          title: 'Kubernetes架构设计',
          description: '请描述一个你设计的生产级Kubernetes集群架构，包括高可用、灾备和扩展性考虑。',
          points: ['架构设计', '高可用', '系统扩展性']
        },
        {
          title: 'CI/CD最佳实践',
          description: '你认为在大型项目中实现高效CI/CD的关键因素是什么？请结合实际经验说明。',
          points: ['自动化测试', '持续部署', '工作流设计']
        },
        {
          title: '容器化迁移策略',
          description: '当你需要将传统应用迁移到容器环境中时，你会采取什么样的策略和步骤？',
          points: ['迁移方法', '风险控制', '实践经验']
        }
      ]
    }
  ]
  
  // 简历列表相关
  const searchQuery = ref('')
  const allResumes = ref([])  // 保存所有简历的原始数据
  const resumes = ref([])
  const selectedResumeId = ref(null)
  const activeTab = ref('evaluation')
  
  // 计算属性
  const filteredResumes = computed(() => {
    // 先根据职位过滤
    let result = resumes.value
    
    // 再根据搜索词过滤
    if (searchQuery.value) {
      const query = searchQuery.value.toLowerCase()
      result = result.filter(resume => 
        resume.name.toLowerCase().includes(query) ||
        (resume.position && resume.position.toLowerCase().includes(query))
      )
    }
    
    return result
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
  
  const handleResumeSelect = async (resume) => {
    selectedResumeId.value = resume.id
    
    try {
      // 检查是否有已保存的评估结果
      const checkResponse = await api.checkEvaluationExists(resume.id)
      
      if (checkResponse.data.status === 200 && checkResponse.data.data.exists) {
        // 获取保存的评估结果
        const getResponse = await api.getEvaluationFile(resume.id)
        
        if (getResponse.data.status === 200 && getResponse.data.data.length > 0) {
          // 使用最新的评估结果
          const latestEvaluation = getResponse.data.data[getResponse.data.data.length - 1]
          const evaluationResult = latestEvaluation.evaluationResult
          
          // 将评估结果转换为页面需要的格式
          const resumeIndex = resumes.value.findIndex(r => r.id === resume.id)
          if (resumeIndex !== -1) {
            // 更新简历数据，保留原有基本信息，添加评估结果
            const updatedResume = {
              ...resumes.value[resumeIndex],
              // 基本信息
              id: resume.id,
              name: resume.name,
              position: evaluationResult.best_fit_position || '前端工程师',
              createTime: resume.createTime || resume.create_time,
              
              // 评分信息
              score: Math.round(evaluationResult.overall_match_score / 10 * 10) / 10, // 转换为 1-10 分制
              
              // 技能评估转换
              skills: evaluationResult.skills_evaluation.map(skill => ({
                name: skill.skill_name,
                match: skill.score * 20, // 将 1-5 分转换为百分比
                description: skill.comments
              })),
              
              // 工作经验
              experiences: evaluationResult.work_experiences || [],
              
              // 教育信息
              educationScore: evaluationResult.education_info?.score || 4,
              majorMatch: evaluationResult.education_match?.matched ? 85 : 60,
              highestEducation: evaluationResult.education_info?.highest_degree || '本科',
              school: evaluationResult.education_info?.school || '未知',
              major: evaluationResult.education_info?.major || '未知',
              graduationYear: evaluationResult.education_info?.graduation_year || '未知',
              
              // 优势和劣势
              strengths: evaluationResult.strengths || [],
              weaknesses: evaluationResult.weaknesses || [],
              
              // 建议
              suggestions: evaluationResult.overall_comments || '',
              
              // 面试建议转换为问题格式
              suggestedQuestions: formatInterviewQuestions(evaluationResult.interview_suggestions || []),
              
              // 额外信息
              positionTemplate: latestEvaluation.templateIds?.length > 0 
                ? `已评估 ${latestEvaluation.templateIds.length} 个职位` 
                : '未知模板',
              hasEvaluation: true
            }
            
            // 更新 resumes 中的数据
            resumes.value[resumeIndex] = updatedResume
            
            // 同时更新 allResumes 中的数据
            const allResumeIndex = allResumes.value.findIndex(r => r.id === resume.id)
            if (allResumeIndex !== -1) {
              allResumes.value[allResumeIndex] = updatedResume
            }
            

          }
        }
      }
    } catch (error) {
      console.error('加载评估结果失败:', error)
      // 不影响正常使用，只是没有评估结果
    }
  }
  
  // 将面试建议转换为问题格式
  const formatInterviewQuestions = (suggestions) => {
    if (!suggestions || !Array.isArray(suggestions)) return []
    
    return suggestions.map((suggestion, index) => {
      // 如果建议是字符串格式
      if (typeof suggestion === 'string') {
        // 尝试从字符串中提取标题和内容
        const colonIndex = suggestion.indexOf('：')
        if (colonIndex > 0) {
          const title = suggestion.substring(0, colonIndex).trim()
          const description = suggestion.substring(colonIndex + 1).trim()
          return {
            title: title,
            description: description,
            points: extractKeyPoints(description)
          }
        }
        
        return {
          title: `面试问题 ${index + 1}`,
          description: suggestion,
          points: extractKeyPoints(suggestion)
        }
      }
      
      // 如果已经是对象格式
      return {
        title: suggestion.title || `面试问题 ${index + 1}`,
        description: suggestion.description || suggestion.content || suggestion,
        points: suggestion.points || extractKeyPoints(suggestion.description || suggestion.content || suggestion)
      }
    })
  }
  
  // 从描述中提取关键点
  const extractKeyPoints = (description) => {
    const keywords = ['技术', '能力', '经验', '项目', '架构', '设计', '优化', '团队', '沟通', '学习']
    const points = []
    
    keywords.forEach(keyword => {
      if (description.includes(keyword)) {
        points.push(keyword)
      }
    })
    
    return points.length > 0 ? points : ['综合能力', '技术深度', '问题解决']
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
  
  const handleDeleteResume = async () => {
    if (!selectedResume.value) return
    
    try {
      await ElMessageBox.confirm(
        `确定要删除简历"${selectedResume.value.name}"吗？`,
        '提示',
        {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning'
        }
      )
      
      const response = await api.deleteResume({
        resumeId: selectedResume.value.id
      })
      
      if (response.data.status === 200) {
        ElMessage.success('删除成功')
        
        // 从列表中移除
        resumes.value = resumes.value.filter(r => r.id !== selectedResume.value.id)
        allResumes.value = allResumes.value.filter(r => r.id !== selectedResume.value.id)
        
        // 选择下一个简历
        if (resumes.value.length > 0) {
          selectedResumeId.value = resumes.value[0].id
          await handleResumeSelect(resumes.value[0])
        } else {
          selectedResumeId.value = null
        }
      } else {
        ElMessage.error(response.data.msg || '删除失败')
      }
    } catch (error) {
      if (error !== 'cancel') {
        console.error('删除简历失败:', error)
        ElMessage.error('删除失败，请重试')
      }
    }
  }
  
  // 获取简历列表
  const fetchResumeList = async () => {
    try {
      const response = await api.getResumeList()
      if (response.data.status === 200) {
        // 只获取初筛通过的简历
        const passedResumes = response.data.data.filter(resume => resume.status === 'passed')
        
        // 检查每个简历是否有评估结果
        const evaluatedResumes = []
        for (const resume of passedResumes) {
          try {
            const checkResponse = await api.checkEvaluationExists(resume.id)
            if (checkResponse.data.status === 200 && checkResponse.data.data.exists) {
              // 有评估结果的简历才加入列表
              evaluatedResumes.push({
                id: resume.id,
                name: resume.name,
                position: '待加载',
                createTime: resume.create_time,
                status: resume.status,
                file_type: resume.file_type,
                file_size: resume.file_size,
                hasEvaluation: true
              })
            }
          } catch (error) {
            console.error(`检查简历 ${resume.id} 的评估结果失败:`, error)
          }
        }
        
        // 保存到 allResumes 和 resumes
        allResumes.value = evaluatedResumes
        resumes.value = evaluatedResumes
        
        // 如果有简历，批量加载评估结果
        if (evaluatedResumes.length > 0) {
          await loadAllEvaluationResults(evaluatedResumes)
        } else {
          ElMessage.info('暂无已评估的简历')
        }
      } else {
        ElMessage.error('获取简历列表失败')
      }
    } catch (error) {
      console.error('获取简历列表失败:', error)
      ElMessage.error('获取简历列表失败，请重试')
    }
  }
  
  // 批量加载所有简历的评估结果
  const loadAllEvaluationResults = async (resumeList) => {
    try {
      // 并发加载所有简历的评估结果
      const promises = resumeList.map(async (resume) => {
        try {
          // 检查是否有已保存的评估结果
          const checkResponse = await api.checkEvaluationExists(resume.id)
          
          if (checkResponse.data.status === 200 && checkResponse.data.data.exists) {
            // 获取保存的评估结果
            const getResponse = await api.getEvaluationFile(resume.id)
            
            if (getResponse.data.status === 200 && getResponse.data.data.length > 0) {
              // 使用最新的评估结果
              const latestEvaluation = getResponse.data.data[getResponse.data.data.length - 1]
              const evaluationResult = latestEvaluation.evaluationResult
              
              // 将评估结果转换为页面需要的格式
              const updatedResume = {
                ...resume,
                // 基本信息
                id: resume.id,
                name: resume.name,
                position: evaluationResult.best_fit_position || '前端工程师',
                createTime: resume.createTime || resume.create_time,
                
                // 评分信息
                score: Math.round(evaluationResult.overall_match_score / 10 * 10) / 10, // 转换为 1-10 分制
                
                // 技能评估转换
                skills: evaluationResult.skills_evaluation.map(skill => ({
                  name: skill.skill_name,
                  match: skill.score * 20, // 将 1-5 分转换为百分比
                  description: skill.comments
                })),
                
                // 工作经验
                experiences: evaluationResult.work_experiences || [],
                
                // 教育信息
                educationScore: evaluationResult.education_info?.score || 4,
                majorMatch: evaluationResult.education_match?.matched ? 85 : 60,
                highestEducation: evaluationResult.education_info?.highest_degree || '本科',
                school: evaluationResult.education_info?.school || '未知',
                major: evaluationResult.education_info?.major || '未知',
                graduationYear: evaluationResult.education_info?.graduation_year || '未知',
                
                // 优势和劣势
                strengths: evaluationResult.strengths || [],
                weaknesses: evaluationResult.weaknesses || [],
                
                // 建议
                suggestions: evaluationResult.overall_comments || '',
                
                // 面试建议转换为问题格式
                suggestedQuestions: formatInterviewQuestions(evaluationResult.interview_suggestions || []),
                
                // 额外信息
                positionTemplate: latestEvaluation.templateIds?.length > 0 
                  ? `已评估 ${latestEvaluation.templateIds.length} 个职位` 
                  : '未知模板',
                hasEvaluation: true
              }
              
              // 更新对应的简历数据
              const resumeIndex = resumes.value.findIndex(r => r.id === resume.id)
              if (resumeIndex !== -1) {
                resumes.value[resumeIndex] = updatedResume
              }
              
              // 同时更新 allResumes 中的数据
              const allResumeIndex = allResumes.value.findIndex(r => r.id === resume.id)
              if (allResumeIndex !== -1) {
                allResumes.value[allResumeIndex] = updatedResume
              }
            }
          }
        } catch (error) {
          console.error(`加载简历 ${resume.id} 的评估结果失败:`, error)
          // 单个简历加载失败不影响其他简历
        }
      })
      
      // 等待所有加载完成
      await Promise.all(promises)
      
    } catch (error) {
      console.error('批量加载评估结果失败:', error)
    }
  }
  
  // 生命周期钩子
  onMounted(async () => {
    // 先获取真实的简历列表
    await fetchResumeList()
    
    // 如果没有获取到真实数据，使用模拟数据
    if (resumes.value.length === 0) {
      allResumes.value = mockResumes
      resumes.value = mockResumes
      // 批量加载模拟数据的评估结果
      await loadAllEvaluationResults(mockResumes)
    }
    
    // 获取职位列表
    await fetchPositionList()
    
    // 检查是否有路由参数传递的简历ID（比如从评估页面跳转过来）
    const resumeIdFromRoute = route.query.resumeId
    if (resumeIdFromRoute) {
      const targetResumeId = parseInt(resumeIdFromRoute)
      const targetResume = resumes.value.find(r => r.id === targetResumeId)
      if (targetResume) {
        selectedResumeId.value = targetResumeId
        await handleResumeSelect(targetResume)
        ElMessage.success('已加载指定简历的评估结果')
      }
    } else {
      // 默认选择第一个简历
      if (resumes.value.length > 0) {
        selectedResumeId.value = resumes.value[0].id
        // 第一个简历的评估结果已经在批量加载中处理了，不需要重复加载
      }
    }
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
  
  // 添加岗位类型转换函数
  const getPositionType = (type) => {
    const types = {
      'full-time': '全职',
      'part-time': '兼职',
      'intern': '实习',
      '全职': '全职',
      '兼职': '兼职',
      '实习': '实习'
    }
    return types[type] || type
  }
  
  // 计算岗位匹配度
  const getPositionMatch = (resume) => {
    if (!resume) return 0
    
    // 如果有明确的匹配度属性，直接返回
    if (resume.positionMatch) return resume.positionMatch
    
    // 否则根据技能匹配度计算
    if (resume.skills && resume.skills.length > 0) {
      return Math.round(resume.skills.reduce((sum, skill) => sum + skill.match, 0) / resume.skills.length)
    }
    
    // 如果没有技能数据，返回默认值
    return 75 // 默认值
  }
  
  // 获取选中的简历名称
  const getSelectedResumeName = () => {
    if (!selectedResumeId.value) return ''
    const resume = resumes.value.find(r => r.id === selectedResumeId.value)
    return resume ? resume.name : ''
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
      resumes.value = allResumes.value
      return
    }
    // 根据选中的职位过滤简历列表
    const position = positions.value.find(p => p.id === positionId)
    if (position) {
      // 从原始数据中过滤
      resumes.value = allResumes.value.filter(resume => 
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
        
        // 更新已评估的简历列表
        if (resumes.value) {
          resumes.value = resumes.value.filter(r => r.id !== resume.id)
        }
        
        // 同时更新 allResumes
        if (allResumes.value) {
          allResumes.value = allResumes.value.filter(r => r.id !== resume.id)
        }
        
        // 如果删除的是当前选中的简历，清空选中状态
        if (selectedResumeId.value === resume.id) {
          selectedResumeId.value = null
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
  
  // 添加getDefaultTemplate函数
  // 获取默认职位模板名称
  const getDefaultTemplate = (resume) => {
    if (!resume) return '未知模板'
    
    // 根据职位名称判断可能的模板
    const position = resume.position.toLowerCase()
    
    if (position.includes('前端') || position.includes('front')) {
      return resume.score >= 8 ? '高级前端开发' : '初级前端开发'
    }
    
    if (position.includes('后端') || position.includes('back')) {
      return resume.score >= 8 ? '高级后端开发' : '初级后端开发'
    }
    
    if (position.includes('全栈') || position.includes('full')) {
      return '全栈开发工程师'
    }
    
    if (position.includes('ai') || position.includes('人工智能') || position.includes('机器学习')) {
      return 'AI研发工程师'
    }
    
    return '通用开发模板'
  }
  
  const router = useRouter()
  const route = useRoute()
  
  const evaluateResume = async (resumeId) => {
    // 评估简历的函数实现
    try {
      // 这里可以调用实际的评估API或跳转到评估页面
      router.push({
        path: '/evaluation',
        query: { resumeId: resumeId }
      })
    } catch (error) {
      console.error('评估失败:', error)
      ElMessage.error('评估失败，请重试')
    }
  }
  
  const handleScheduleInterview = () => {
    if (!selectedResumeId.value) {
      ElMessage.warning('请先选择简历')
      return
    }
    
    const resume = resumes.value.find(r => r.id === selectedResumeId.value)
    if (!resume) {
      ElMessage.error('简历信息不存在')
      return
    }
    
    // 跳转到面试辅助页面，传递候选人信息
    router.push({
      name: 'interview',
      query: {
        resumeId: selectedResumeId.value,
        resumeName: resume.name,
        position: resume.position || '待定'
      }
    })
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
    gap: 1px;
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
    gap: 40px;
    height: 100%;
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
  
  .score-card {
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
    border-radius: 8px;
    transition: all 0.3s ease;
    height: 100%;
    display: flex;
    flex-direction: column;
  }
  
  .score-card:hover {
    box-shadow: 0 6px 16px rgba(0, 0, 0, 0.1);
    transform: translateY(-2px);
  }
  
  .score-summary {
    display: flex;
    justify-content: space-around;
    flex-wrap: wrap;
    border-top: 1px solid #EBEEF5;
    padding-top: 16px;
    margin-top: 16px;
  }
  
  .summary-item {
    margin-bottom: 8px;
    text-align: center;
    min-width: 100px;
  }
  
  .summary-label {
    font-weight: 500;
    color: #606266;
    margin-bottom: 4px;
  }
  
  .summary-value {
    font-size: 18px;
    font-weight: bold;
    color: #303133;
  }
  
  .skills-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
    gap: 16px;
  }
  
  .skill-item {
    margin-bottom: 0;
    padding: 12px;
    border: 1px solid #EBEEF5;
    border-radius: 4px;
    transition: all 0.3s;
  }
  
  .skill-item:hover {
    box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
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
  
  /* 添加面试岗位卡片的样式 */
  .position-card {
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
    border-radius: 8px;
    transition: all 0.3s ease;
    height: 100%;
    display: flex;
    flex-direction: column;
  }
  
  .position-card:hover {
    box-shadow: 0 6px 16px rgba(0, 0, 0, 0.1);
    transform: translateY(-2px);
  }
  
  .position-content {
    padding: 20px;
    display: flex;
    flex-direction: column;
    justify-content: flex-start;
    flex: 1;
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
  
  .position-requirements {
    margin-top: 16px;
    padding-top: 16px;
    border-top: 1px solid #EBEEF5;
  }
  
  .requirement-item {
    display: flex;
    align-items: center;
    margin-bottom: 12px;
    color: #606266;
  }
  
  .requirement-item .el-icon {
    margin-right: 8px;
    color: #909399;
  }
  
  .score-summary {
    display: flex;
    justify-content: space-around;
    flex-wrap: wrap;
    border-top: 1px solid #EBEEF5;
    padding-top: 16px;
    margin-top: 16px;
  }
  
  .position-template {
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
  </style>
  
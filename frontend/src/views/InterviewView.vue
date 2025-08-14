<template>
  <el-container class="interview-container">
    <!-- 顶部导航 -->
    <el-header class="interview-header">
      <div class="header-left">
        <h1 class="page-title">面试辅助系统</h1>
        <div class="nav-buttons">
          <el-button @click="$router.push('/home2')">
            <el-icon><Back /></el-icon>返回主页
          </el-button>
        </div>
      </div>
      <div class="header-right">
        <el-button type="primary" @click="showQuestionBankDialog = true">
          <el-icon><Collection /></el-icon>题库管理
          </el-button>
        <el-button type="success" @click="showNewInterviewDialog = true">
          <el-icon><Plus /></el-icon>创建面试
        </el-button>
      </div>
    </el-header>

    <el-container class="main-container">
      <!-- 左侧面试列表 -->
      <el-aside width="350px" class="interview-aside">
        <div class="aside-header">
          <el-segmented v-model="interviewFilter" :options="filterOptions" />
          <el-input
            v-model="searchQuery"
            placeholder="搜索候选人..."
            prefix-icon="Search"
            clearable
            class="search-input"
          />
        </div>

        <div class="interview-list">
          <el-scrollbar>
            <el-tabs v-model="activeTab" class="interview-tabs">
              <el-tab-pane label="待面试" name="pending">
                <div v-if="pendingInterviews.length > 0">
                  <div
                    v-for="interview in pendingInterviews"
                    :key="interview.id"
                    class="interview-item"
                    :class="{ active: selectedInterviewId === interview.id }"
                    @click="selectInterview(interview)"
                  >
                    <el-card shadow="hover">
                      <div class="interview-card">
                        <div class="candidate-info">
                          <div class="info-header">
                            <h3>{{ interview.candidateName }}</h3>
                          </div>
                          <p class="position">{{ interview.position }}</p>
                          <p class="schedule-time">
                            <el-icon><Clock /></el-icon>
                            {{ formatDateTime(interview.scheduledTime) }}
                          </p>
                        </div>
                        <div class="interview-meta">
                          <el-tag type="info" size="small">{{ interview.round }}</el-tag>
                          <el-tag type="success" size="small" v-if="interview.type">
                            {{ interview.type }}
                          </el-tag>
                        </div>
                      </div>
                    </el-card>
                  </div>
                </div>
                <el-empty v-else description="暂无待面试安排" />
              </el-tab-pane>

              <el-tab-pane label="进行中" name="ongoing">
                <div v-if="ongoingInterviews.length > 0">
                  <div
                    v-for="interview in ongoingInterviews"
                    :key="interview.id"
                    class="interview-item"
                    :class="{ active: selectedInterviewId === interview.id }"
                    @click="selectInterview(interview)"
                  >
                    <el-card shadow="hover">
                      <div class="interview-card">
                        <div class="candidate-info">
                          <div class="info-header">
                            <h3>{{ interview.candidateName }}</h3>
                            <el-tag size="small" type="success">进行中</el-tag>
                          </div>
                          <p class="position">{{ interview.position }}</p>
                          <div class="progress-info">
                            <el-progress :percentage="interview.progress" />
                            <span class="duration">{{ interview.duration }} 分钟</span>
                          </div>
                        </div>
                      </div>
                    </el-card>
                  </div>
                </div>
                <el-empty v-else description="暂无进行中的面试" />
              </el-tab-pane>

              <el-tab-pane label="已完成" name="completed">
                <div v-if="completedInterviews.length > 0">
                  <div
                    v-for="interview in completedInterviews"
                    :key="interview.id"
                    class="interview-item"
                    :class="{ active: selectedInterviewId === interview.id }"
                    @click="selectInterview(interview)"
                  >
                    <el-card shadow="hover">
                      <div class="interview-card">
                        <div class="candidate-info">
                          <div class="info-header">
                            <h3>{{ interview.candidateName }}</h3>
                            <el-tag 
                              size="small" 
                              :type="getResultType(interview.result)"
                            >
                              {{ interview.result }}
                            </el-tag>
                          </div>
                          <p class="position">{{ interview.position }}</p>
                          <p class="complete-time">
                            完成时间：{{ formatDate(interview.completedTime) }}
                          </p>
                        </div>
                        <div class="score-preview">
                          <span class="score-label">综合评分</span>
                          <span class="score-value">{{ interview.score }}/10</span>
                        </div>
                        <div class="delete-action">
                          <el-button
                            type="danger"
                            size="small"
                            circle
                            @click.stop="deleteInterview(interview)"
                          >
                            <el-icon><Delete /></el-icon>
                          </el-button>
                        </div>
                      </div>
                    </el-card>
                  </div>
                </div>
                <el-empty v-else description="暂无已完成的面试" />
              </el-tab-pane>
            </el-tabs>
          </el-scrollbar>
        </div>
      </el-aside>

      <!-- 主内容区 -->
      <el-main class="interview-main">
        <template v-if="selectedInterview">
          <!-- 待面试状态 - 面试准备 -->
          <div v-if="selectedInterview.status === 'pending'" class="interview-prepare">
            <div class="prepare-header">
              <h2>面试准备</h2>
              <el-button type="primary" @click="startInterview">
                <el-icon><VideoPlay /></el-icon>开始面试
              </el-button>
            </div>

            <!-- 候选人信息卡片 和 面试注意事项卡片 -->
            <el-row :gutter="20" style="display: flex; align-items: stretch;">
              <el-col :span="12" style="display: flex;">
                <el-card class="candidate-card" style="width: 100%; display: flex; flex-direction: column;">
                  <template #header>
                    <div class="card-header">
                      <span>候选人信息</span>
                      <el-button text @click="viewResume">查看简历</el-button>
                    </div>
                  </template>
                  <div class="candidate-detail" style="flex-grow: 1;">
                    <el-descriptions :column="1" border>
                      <el-descriptions-item label="姓名">
                        {{ selectedInterview.candidateName }}
                      </el-descriptions-item>
                      <el-descriptions-item label="应聘职位">
                        {{ selectedInterview.position }}
                      </el-descriptions-item>
                      <el-descriptions-item label="面试轮次">
                        {{ selectedInterview.round }}
                      </el-descriptions-item>
                      <el-descriptions-item label="面试官">
                        {{ selectedInterview.interviewer }}
                      </el-descriptions-item>
                      <el-descriptions-item label="预计时长">
                        {{ selectedInterview.duration }} 分钟
                      </el-descriptions-item>
                    </el-descriptions>
                  </div>
                </el-card>
              </el-col>

              <el-col :span="12" style="display: flex;">
                 <!-- 面试注意事项 -->
                 <el-card class="notes-card" style="width: 100%; display: flex; flex-direction: column;">
                   <template #header>
                     <span>面试注意事项</span>
                   </template>
                   <el-timeline style="flex-grow: 1; overflow-y: auto; padding: 10px;">
                     <el-timeline-item
                       v-for="note in interviewNotes"
                       :key="note.id"
                       :type="note.type"
                       :icon="note.icon"
                     >
                       <h4>{{ note.title }}</h4>
                       <p>{{ note.content }}</p>
                     </el-timeline-item>
                   </el-timeline>
                 </el-card>
              </el-col>
            </el-row>

            <!-- 推荐面试问题 -->
            <el-card class="questions-card">
              <template #header>
                <div class="card-header">
                  <span>推荐面试问题</span>
                  <div class="question-filters">
                    <el-button 
                      type="primary" 
                      size="small"
                      :loading="generatingQuestions"
                      @click="openAISourceSelectionDialog"
                    >
                      <el-icon><MagicStick /></el-icon>
                      AI生成问题
                    </el-button>
                  </div>
                </div>
              </template>
              <div class="questions-list">
                <div class="questions-container">
                  <div
                    v-for="question in allQuestions"
                    :key="question.id"
                    class="question-item"
                  >
                    <div class="question-content">
                      <span class="question-text">{{ question.text }}</span>
                      <div class="question-actions">
                        <el-button
                          type="primary"
                          size="small"
                          text
                          @click="editQuestion(question)"
                        >
                          <el-icon><Edit /></el-icon>
                        </el-button>
                        <el-button
                          type="danger"
                          size="small"
                          text
                          @click="deleteQuestion(question)"
                        >
                          <el-icon><Delete /></el-icon>
                        </el-button>
                      </div>
                    </div>
                    <div class="question-meta">
                      <el-tag size="small" type="info">{{ question.difficulty }}</el-tag>
                      <el-tag size="small">{{ question.type }}</el-tag>
                      <el-tag v-if="question.related_skill" size="small" type="warning">
                        {{ question.related_skill }}
                      </el-tag>
                    </div>
                    <div class="question-tips" v-if="question.tips">
                      <p class="tips-label">
                        <el-icon><InfoFilled /></el-icon>评估要点：
                      </p>
                      <p class="tips-content">{{ question.tips }}</p>
                    </div>
                    <div class="question-expected" v-if="question.expected_answer">
                      <p class="expected-label">
                        <el-icon><CircleCheck /></el-icon>期望回答：
                      </p>
                      <p class="expected-content">{{ question.expected_answer }}</p>
                    </div>
                    <div class="question-followup" v-if="question.follow_up">
                      <p class="followup-label">
                        <el-icon><QuestionFilled /></el-icon>追问问题：
                      </p>
                      <p class="followup-content">{{ question.follow_up }}</p>
                    </div>
                  </div>
                  <!-- 添加新问题按钮 -->
                  <div class="add-question-container">
                    <el-button
                      type="primary"
                      size="large"
                      @click="addNewQuestion"
                      class="add-question-btn"
                    >
                      <el-icon><Plus /></el-icon>
                      添加新问题
                    </el-button>
                  </div>
                </div>
              </div>
            </el-card>


          </div>

          <!-- 进行中状态 - 实时辅助 -->
          <div v-else-if="selectedInterview.status === 'ongoing'" class="interview-ongoing">
            <div class="ongoing-header">
              <div class="header-info">
                <h2>{{ selectedInterview.candidateName }} - {{ selectedInterview.position }}</h2>
                <div class="timer">
                  <el-icon><Timer /></el-icon>
                  <span>{{ formatTimer(interviewTimer) }}</span>
                </div>
              </div>
              <div class="header-actions">
                <el-button @click="pauseInterview">
                  <el-icon><VideoPause /></el-icon>暂停
                </el-button>
                <el-button type="warning" @click="revertToPending">
                  <el-icon><RefreshLeft /></el-icon>退回待面试
                </el-button>
                <el-button type="danger" @click="endInterview">
                  <el-icon><CircleClose /></el-icon>结束面试
                </el-button>
              </div>
            </div>

            <el-row :gutter="20" class="ongoing-content">
              <!-- 左侧问题面板 -->
              <el-col :span="8">
                <el-card class="questions-panel">
                  <template #header>
                    <span>面试问题</span>
                  </template>
                  <div class="questions-timeline">
                    <el-scrollbar>
                      <div
                        v-for="(question, index) in interviewQuestions"
                        :key="question.id"
                        class="timeline-item"
                        :class="{ 
                          active: currentQuestionIndex === index,
                          completed: question.completed 
                        }"
                        @click="selectQuestion(index)"
                      >
                        <div class="timeline-marker">
                          <span v-if="question.completed">✓</span>
                          <span v-else>{{ index + 1 }}</span>
                        </div>
                        <div class="timeline-content">
                          <p class="question-title">{{ question.text }}</p>
                          <div class="question-brief-info">
                            <el-tag size="mini" v-if="question.type">{{ question.type }}</el-tag>
                            <el-tag size="mini" type="info" v-if="question.difficulty">{{ question.difficulty }}</el-tag>
                          </div>
                          <div class="question-status">
                            <el-tag 
                              size="small" 
                              :type="question.completed ? 'success' : 'info'"
                            >
                              {{ question.completed ? '已完成' : '待回答' }}
                            </el-tag>
                            <span class="question-time" v-if="question.duration">
                              {{ question.duration }}s
                            </span>
                          </div>
                        </div>
                      </div>
                    </el-scrollbar>
                  </div>
                  <div class="questions-actions">
                    <el-button 
                      size="small" 
                      @click="addQuestion"
                      type="primary"
                      plain
                    >
                      <el-icon><Plus /></el-icon>追加问题
                    </el-button>
                  </div>
                </el-card>
              </el-col>

              <!-- 中间记录面板 -->
              <el-col :span="10">
                <el-card class="record-panel">
                  <template #header>
                    <div class="panel-header">
                      <span>面试记录</span>
                      <div class="record-actions">
                        <el-button 
                          :type="isRecording ? 'danger' : 'primary'"
                          size="small"
                          @click="toggleRecording"
                        >
                          <el-icon>
                            <Microphone v-if="!isRecording" />
                            <MicrophoneOff v-else />
                          </el-icon>
                          {{ isRecording ? '停止录音' : '开始录音' }}
                        </el-button>
                      </div>
                    </div>
                  </template>
                  
                  <div class="current-question">
                    <h3>当前问题</h3>
                    <p class="question-text">{{ currentQuestion.text }}</p>
                    
                    <!-- 问题信息标签 -->
                    <div class="question-info-tags" v-if="currentQuestion.type || currentQuestion.difficulty || currentQuestion.related_skill">
                      <el-tag size="small" v-if="currentQuestion.type">{{ currentQuestion.type }}</el-tag>
                      <el-tag size="small" type="info" v-if="currentQuestion.difficulty">{{ currentQuestion.difficulty }}</el-tag>
                      <el-tag size="small" type="warning" v-if="currentQuestion.related_skill">{{ currentQuestion.related_skill }}</el-tag>
                    </div>
                    
                    <!-- 评估要点 -->
                    <div class="question-tips" v-if="currentQuestion.tips">
                      <p class="tips-label">
                        <el-icon><InfoFilled /></el-icon>评估要点：
                      </p>
                      <p class="tips-content">{{ currentQuestion.tips }}</p>
                    </div>
                    
                    <!-- 期望回答 -->
                    <div class="question-expected" v-if="currentQuestion.expected_answer">
                      <p class="expected-label">
                        <el-icon><CircleCheck /></el-icon>期望回答：
                      </p>
                      <p class="expected-content">{{ currentQuestion.expected_answer }}</p>
                    </div>
                    
                    <!-- 追问建议 -->
                    <div class="question-guide" v-if="currentQuestion.guide && currentQuestion.guide.length > 0">
                      <p class="guide-label">
                        <el-icon><QuestionFilled /></el-icon>追问建议：
                      </p>
                      <ul class="guide-list">
                        <li v-for="(guide, idx) in currentQuestion.guide" :key="idx">
                          {{ guide }}
                        </li>
                      </ul>
                    </div>
                  </div>

                  <div class="answer-record">
                    <h4>候选人回答</h4>
                    <el-input
                      v-model="currentAnswer"
                      type="textarea"
                      :rows="6"
                      placeholder="记录候选人的回答要点..."
                    />
                    
                    <div class="ai-suggestions" v-if="aiSuggestions.length > 0">
                      <p class="suggestions-label">
                        <el-icon><MagicStick /></el-icon>AI 建议追问：
                      </p>
                      <div class="suggestions-list">
                        <el-tag
                          v-for="(suggestion, idx) in aiSuggestions"
                          :key="idx"
                          class="suggestion-tag"
                          @click="useSuggestion(suggestion)"
                        >
                          {{ suggestion }}
                        </el-tag>
                      </div>
                    </div>
                  </div>

                  <div class="record-footer">
                    <el-button @click="saveAnswer" type="primary">
                      保存并下一题
                    </el-button>
                  </div>
                </el-card>
              </el-col>

              <!-- 右侧评分面板 -->
              <el-col :span="6">
                <el-card class="scoring-panel">
                  <template #header>
                    <span>实时评分</span>
                  </template>
                  <div class="scoring-content">
                    <div class="score-dimension" v-for="dimension in scoreDimensions" :key="dimension.id">
                      <div class="dimension-header">
                        <span class="dimension-name">{{ dimension.name }}</span>
                        <el-rate
                          v-model="dimension.score"
                          :max="5"
                          show-score
                          :texts="['差', '较差', '一般', '良好', '优秀']"
                        />
                      </div>
                      <el-input
                        v-model="dimension.comment"
                        type="textarea"
                        :rows="2"
                        placeholder="评价说明..."
                        size="small"
                      />
                    </div>

                    <div class="overall-impression">
                      <h4>整体印象</h4>
                      <el-input
                        v-model="overallImpression"
                        type="textarea"
                        :rows="3"
                        placeholder="记录对候选人的整体印象..."
                      />
                    </div>
                  </div>
                </el-card>
              </el-col>
            </el-row>
          </div>

          <!-- 已完成状态 - 面试报告 -->
          <div v-else-if="selectedInterview.status === 'completed'" class="interview-report">
            <div class="report-header">
              <h2>面试报告</h2>
              <div class="report-actions">
                <el-button @click="exportReport">
                  <el-icon><Download /></el-icon>导出报告
                </el-button>
                <el-button type="primary" @click="shareReport">
                  <el-icon><Share /></el-icon>分享报告
                </el-button>
              </div>
            </div>

            <!-- 面试概况 -->
            <el-card class="report-summary">
              <el-descriptions :column="4" border>
                <el-descriptions-item label="候选人">
                  {{ selectedInterview.candidateName }}
                </el-descriptions-item>
                <el-descriptions-item label="应聘职位">
                  {{ selectedInterview.position }}
                </el-descriptions-item>
                <el-descriptions-item label="面试时间">
                  {{ formatDateTime(selectedInterview.completedTime) }}
                </el-descriptions-item>
                <el-descriptions-item label="面试时长">
                  {{ selectedInterview.duration }} 分钟
                </el-descriptions-item>
                <el-descriptions-item label="面试官">
                  {{ selectedInterview.interviewer }}
                </el-descriptions-item>
                <el-descriptions-item label="面试轮次">
                  {{ selectedInterview.round }}
                </el-descriptions-item>
                <el-descriptions-item label="综合评分">
                  <el-tag :type="getScoreType(selectedInterview.score)">
                    {{ selectedInterview.score }}/10
                  </el-tag>
                </el-descriptions-item>
                <el-descriptions-item label="面试结果">
                  <el-tag :type="getResultType(selectedInterview.result)">
                    {{ selectedInterview.result }}
                  </el-tag>
                </el-descriptions-item>
              </el-descriptions>
            </el-card>

            <!-- 评分详情 -->
            <el-row :gutter="20">
              <el-col :span="12">
                <el-card class="score-detail-card">
                  <template #header>
                    <span>各维度评分</span>
                  </template>
                  <div class="score-chart" ref="scoreChart"></div>
                </el-card>
              </el-col>
              <el-col :span="12">
                <el-card class="score-breakdown">
                  <template #header>
                    <span>评分明细</span>
                  </template>
                  <div class="breakdown-list">
                    <div
                      v-for="dimension in selectedInterview.scoreDimensions"
                      :key="dimension.id"
                      class="breakdown-item"
                    >
                      <div class="breakdown-header">
                        <span class="dimension-name">{{ dimension.name }}</span>
                        <div class="dimension-score">
                          <el-rate
                            :model-value="dimension.score"
                            disabled
                            show-score
                            :colors="['#99A9BF', '#F7BA2A', '#FF9900']"
                          />
                        </div>
                      </div>
                      <p class="dimension-comment">{{ dimension.comment }}</p>
                    </div>
                  </div>
                </el-card>
              </el-col>
            </el-row>

            <!-- 面试问答记录 -->
            <el-card class="qa-record">
              <template #header>
                <span>面试问答记录</span>
              </template>
              <el-timeline>
                <el-timeline-item
                  v-for="qa in selectedInterview.qaRecords"
                  :key="qa.id"
                  :timestamp="formatTime(qa.timestamp)"
                >
                  <div class="qa-item">
                    <h4 class="qa-question">
                      <el-icon><QuestionFilled /></el-icon>
                      {{ qa.question }}
                    </h4>
                    <div class="qa-answer">
                      <p>{{ qa.answer }}</p>
                    </div>
                    <div class="qa-evaluation" v-if="qa.evaluation">
                      <el-tag size="small" :type="getEvaluationType(qa.evaluation.score)">
                        {{ qa.evaluation.label }}
                      </el-tag>
                      <span class="evaluation-comment">{{ qa.evaluation.comment }}</span>
                    </div>
                  </div>
                </el-timeline-item>
              </el-timeline>
            </el-card>

            <!-- 面试官评语 -->
            <el-card class="interviewer-comments">
              <template #header>
                <span>面试官评语</span>
              </template>
              <div class="comments-content">
                <div class="strengths">
                  <h4>
                    <el-icon><CircleCheckFilled /></el-icon>
                    优势亮点
                  </h4>
                  <ul>
                    <li v-for="(strength, index) in selectedInterview.strengths" :key="index">
                      {{ strength }}
                    </li>
                  </ul>
                </div>
                <div class="weaknesses">
                  <h4>
                    <el-icon><WarningFilled /></el-icon>
                    待改进项
                  </h4>
                  <ul>
                    <li v-for="(weakness, index) in selectedInterview.weaknesses" :key="index">
                      {{ weakness }}
                    </li>
                  </ul>
                </div>
                <div class="overall-comments">
                  <h4>综合评价</h4>
                  <p>{{ selectedInterview.overallComments }}</p>
                </div>
                <div class="recommendation">
                  <h4>录用建议</h4>
                  <el-tag :type="getRecommendationType(selectedInterview.recommendation)">
                    {{ selectedInterview.recommendation }}
                  </el-tag>
                  <p class="recommendation-reason">{{ selectedInterview.recommendationReason }}</p>
                </div>
              </div>
            </el-card>
          </div>
        </template>
        <el-empty v-else description="请选择面试查看详情" />
      </el-main>
    </el-container>

    <!-- 创建面试对话框 -->
    <el-dialog
      v-model="showNewInterviewDialog"
      title="创建面试"
      width="600px"
      destroy-on-close
    >
      <el-form
        ref="interviewFormRef"
        :model="interviewForm"
        :rules="interviewRules"
        label-width="100px"
      >
        <el-form-item label="候选人" prop="candidateId">
          <el-select
            v-model="interviewForm.candidateId"
            placeholder="请选择候选人"
            filterable
          >
            <el-option
              v-for="candidate in availableCandidates"
              :key="candidate.id"
              :label="`${candidate.name} - ${candidate.position}`"
              :value="candidate.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="面试时间" prop="scheduledTime">
          <el-date-picker
            v-model="interviewForm.scheduledTime"
            type="datetime"
            placeholder="选择面试时间"
            :disabled-date="disabledDate"
          />
        </el-form-item>
        <el-form-item label="面试轮次" prop="round">
          <el-select v-model="interviewForm.round" placeholder="请选择面试轮次">
            <el-option label="初试" value="初试" />
            <el-option label="复试" value="复试" />
            <el-option label="终试" value="终试" />
            <el-option label="HR面试" value="HR面试" />
          </el-select>
        </el-form-item>
        <el-form-item label="面试类型" prop="type">
          <el-select v-model="interviewForm.type" placeholder="请选择面试类型">
            <el-option label="技术面试" value="技术面试" />
            <el-option label="综合面试" value="综合面试" />
            <el-option label="行为面试" value="行为面试" />
          </el-select>
        </el-form-item>
        <el-form-item label="面试官" prop="interviewer">
          <el-input v-model="interviewForm.interviewer" placeholder="请输入面试官姓名" />
        </el-form-item>
        <el-form-item label="预计时长" prop="duration">
          <el-input-number
            v-model="interviewForm.duration"
            :min="30"
            :max="180"
            :step="15"
          />
          <span class="unit">分钟</span>
        </el-form-item>
        <el-form-item label="备注" prop="notes">
          <el-input
            v-model="interviewForm.notes"
            type="textarea"
            :rows="3"
            placeholder="请输入备注信息"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="showNewInterviewDialog = false">取消</el-button>
          <el-button type="primary" @click="createInterview">确定</el-button>
        </span>
      </template>
    </el-dialog>

    <!-- 题库管理对话框 -->
    <el-dialog
      v-model="showQuestionBankDialog"
      title="题库管理"
      width="80%" 
      destroy-on-close 
    >
      <el-container style="height: 60vh;"> 
        <!-- Left Side: Bank Collections List -->
        <el-aside width="250px" style="border-right: 1px solid #ebeef5; padding-right: 10px;">
          <h4 style="margin-top: 0; margin-bottom: 10px; color: #303133;">题库集列表</h4>
          <el-scrollbar>
            <el-menu
              :default-active="selectedBankCollectionId"
              @select="handleBankCollectionSelect"
            >
              <el-menu-item 
                v-for="collection in bankCollections" 
                :key="collection.id" 
                :index="collection.id"
              >
                <el-icon><Collection /></el-icon> <!-- Consider a more specific icon if available -->
                <span>{{ collection.name }}</span>
              </el-menu-item>
            </el-menu>
          </el-scrollbar>
          <div style="margin-top: 15px; text-align: center;">
            <el-button size="small" type="primary" plain disabled>
                <el-icon><Plus /></el-icon> 新建题库集 (开发中)
            </el-button>
          </div>
        </el-aside>

        <!-- Right Side: Questions in Selected Collection -->
        <el-main style="padding-left: 20px;">
          <div v-if="selectedBankCollectionId || bankCollections.length === 0">
            <div class="qb-controls">
              <el-input 
                v-model="qbSearchQuery" 
                placeholder="搜索题目内容、类型、技能..." 
                clearable 
                prefix-icon="Search"
              />
              <el-select v-model="qbFilterType" placeholder="题目类型" clearable>
                <el-option label="技术问题" value="技术问题"/>
                <el-option label="行为问题" value="行为问题"/>
                <el-option label="情景问题" value="情景问题"/>
                <el-option label="综合问题" value="综合问题"/>
              </el-select>
              <el-select v-model="qbFilterDifficulty" placeholder="难度等级" clearable>
                <el-option label="简单" value="简单"/>
                <el-option label="中等" value="中等"/>
                <el-option label="困难" value="困难"/>
              </el-select>
              <el-button 
                type="primary" 
                @click="openAddQuestionToBankDialog" 
                :disabled="!selectedBankCollectionId && bankCollections.length > 0"
              >
                <el-icon><Plus /></el-icon> 添加新题目到当前题库集
              </el-button>
            </div>

            <el-table :data="filteredBankQuestions" style="width: 100%" height="calc(60vh - 120px)" v-loading="qbLoading" border>
              <el-table-column type="index" width="50" label="序号" />
              <el-table-column prop="text" label="题目内容" min-width="250">
                <template #default="scope">
                  <div style="white-space: pre-wrap;">{{ scope.row.text }}</div>
                </template>
              </el-table-column>
              <el-table-column prop="type" label="类型" width="100">
                <template #default="scope">
                  <el-tag size="small">{{ scope.row.type }}</el-tag>
                </template>
              </el-table-column>
              <el-table-column prop="difficulty" label="难度" width="90">
                <template #default="scope">
                  <el-tag :type="getDifficultyTagType(scope.row.difficulty)" size="small">{{ scope.row.difficulty }}</el-tag>
                </template>
              </el-table-column>
              <el-table-column prop="related_skill" label="相关技能" width="120">
                <template #default="scope">
                    <el-tag v-if="scope.row.related_skill" type="warning" size="small">{{ scope.row.related_skill }}</el-tag>
                    <span v-else>-</span>
                </template>
              </el-table-column>
              <el-table-column prop="tips" label="评估要点" min-width="180">
                <template #default="scope">
                  <div style="white-space: pre-wrap; font-size: 12px; color: #606266;">{{ scope.row.tips || '-' }}</div>
                </template>
              </el-table-column>
              <el-table-column label="操作" width="150" fixed="right">
                <template #default="scope">
                  <div style="display: flex; align-items: center;">
                    <el-button size="small" text type="primary" @click="openEditQuestionFromBankDialog(scope.row)">
                      <el-icon><Edit /></el-icon> 编辑
                    </el-button>
                    <el-button size="small" text type="danger" @click="handleDeleteBankQuestion(scope.row)">
                      <el-icon><Delete /></el-icon> 删除
                    </el-button>
                  </div>
                </template>
              </el-table-column>
              <template #empty>
                <el-empty :description="selectedBankCollectionId ? '当前题库集为空，请添加题目' : (bankCollections.length === 0 ? '暂无任何题库集，请先创建' : '请从左侧选择一个题库集')" />
              </template>
            </el-table>
          </div>
          <el-empty v-else description="请从左侧选择一个题库集以查看或管理问题。" />
        </el-main>
      </el-container>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="showQuestionBankDialog = false">关闭</el-button>
        </span>
      </template>
    </el-dialog>

    <!-- 评分对话框 -->
    <el-dialog v-model="showScoreDialog" title="面试评分" width="600px">
      <el-form :model="scoreForm" label-width="100px">
        <el-form-item label="技术能力">
          <el-rate v-model="scoreForm.technical" :colors="rateColors" />
          <span class="rate-text">{{ scoreForm.technical }}分</span>
        </el-form-item>
        <el-form-item label="沟通能力">
          <el-rate v-model="scoreForm.communication" :colors="rateColors" />
          <span class="rate-text">{{ scoreForm.communication }}分</span>
        </el-form-item>
        <el-form-item label="问题解决">
          <el-rate v-model="scoreForm.problemSolving" :colors="rateColors" />
          <span class="rate-text">{{ scoreForm.problemSolving }}分</span>
        </el-form-item>
        <el-form-item label="团队协作">
          <el-rate v-model="scoreForm.teamwork" :colors="rateColors" />
          <span class="rate-text">{{ scoreForm.teamwork }}分</span>
        </el-form-item>
        <el-form-item label="综合评价">
          <el-input
            v-model="scoreForm.comments"
            type="textarea"
            :rows="3"
            placeholder="请输入综合评价"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showScoreDialog = false">取消</el-button>
        <el-button type="primary" @click="handleScoreSubmit">确定</el-button>
      </template>
    </el-dialog>

    <!-- 问题编辑对话框 -->
    <el-dialog 
      v-model="showQuestionDialog" 
      :title="editingQuestion ? '编辑问题' : '添加问题'" 
      width="600px"
    >
      <el-form :model="questionForm" label-width="100px">
        <el-form-item label="问题内容" required>
          <el-input
            v-model="questionForm.text"
            type="textarea"
            :rows="3"
            placeholder="请输入问题内容"
          />
        </el-form-item>
        <el-form-item label="问题类型">
          <el-select v-model="questionForm.type" placeholder="请选择">
            <el-option label="技术问题" value="技术问题" />
            <el-option label="行为问题" value="行为问题" />
            <el-option label="情景问题" value="情景问题" />
          </el-select>
        </el-form-item>
        <el-form-item label="难度等级">
          <el-select v-model="questionForm.difficulty" placeholder="请选择">
            <el-option label="简单" value="简单" />
            <el-option label="中等" value="中等" />
            <el-option label="困难" value="困难" />
          </el-select>
        </el-form-item>
        <el-form-item label="相关技能">
          <el-input v-model="questionForm.related_skill" placeholder="相关技能（选填）" />
        </el-form-item>
        <el-form-item label="评估要点">
          <el-input
            v-model="questionForm.tips"
            type="textarea"
            :rows="2"
            placeholder="此问题的评估要点"
          />
        </el-form-item>
        <el-form-item label="期望回答">
          <el-input
            v-model="questionForm.expected_answer"
            type="textarea"
            :rows="2"
            placeholder="期望的回答方向（选填）"
          />
        </el-form-item>
        <el-form-item label="追问问题">
          <el-input
            v-model="questionForm.follow_up"
            placeholder="可能的追问问题（选填）"
          />
        </el-form-item>
        <el-form-item label="关键词">
          <el-input 
            v-model="questionForm.keywords" 
            placeholder="逗号分隔，如：java,spring,多线程"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showQuestionDialog = false">取消</el-button>
        <el-button type="primary" @click="saveQuestion">保存</el-button>
      </template>
    </el-dialog>

    <!-- AI生成问题 - 选择题库来源对话框 -->
    <el-dialog 
      v-model="showSelectAISourceDialog" 
      title="选择AI问题生成来源" 
      width="500px"
      destroy-on-close
    >
      <el-form label-width="100px" @submit.prevent="proceedWithAIGeneration">
        <el-form-item label="题库来源">
          <el-select v-model="selectedAISource" placeholder="请选择题库来源" style="width: 100%;">
            <el-option
              v-for="item in aiSourceOptions"
              :key="item.value"
              :label="item.label"
              :value="item.value"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="说明">
           <p style="font-size: 12px; color: #909399; margin: 0; line-height: var(--el-font-line-height-primary); display: flex; align-items: center; min-height: 32px;">
            选择一个题库集将作为AI生成面试问题时的主要参考。
          </p>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showSelectAISourceDialog = false">取消</el-button>
        <el-button type="primary" @click="proceedWithAIGeneration" :loading="generatingQuestions">
          {{ generatingQuestions ? '生成中...' : '开始生成' }}
        </el-button>
      </template>
    </el-dialog>

  </el-container>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import * as echarts from 'echarts'
import { 
  Back, Plus, Search, Clock, Timer, VideoPlay, VideoPause, 
  CircleClose, Collection, Download, Share, InfoFilled,
  QuestionFilled, CircleCheckFilled, WarningFilled,
  Microphone, MicrophoneOff, MagicStick, CircleCheck,
  Edit, Delete, RefreshLeft
} from '@element-plus/icons-vue'
import { formatDate, formatDateTime, formatTime } from '@/utils/format'
import api from '@/api'

const router = useRouter()
const route = useRoute()

// 新增：AI生成问题前的题库选择
const showSelectAISourceDialog = ref(false)
// selectedAISource 将存储选择的题库集ID或标识符
const selectedAISource = ref('ai_default') 

// 直接硬编码 aiSourceOptions 的值以确保显示
const aiSourceOptions = ref([
  { label: 'AI自动推荐 (默认)', value: 'ai_default' },
  { label: '前端工程师 - 初级题库', value: 'collection-frontend-junior' },
  { label: 'Java后端 - 高级题库', value: 'collection-java-senior' },
  { label: '产品经理 - 行为面试题库', value: 'collection-pm-behavioral' }
  // 如果需要，可以继续添加更多硬编码的题库选项
])

// 面试列表相关
const searchQuery = ref('')
const interviewFilter = ref('all')
const filterOptions = ref([
  { label: '全部', value: 'all' },
  { label: '今天', value: 'today' },
  { label: '本周', value: 'week' },
  { label: '本月', value: 'month' }
])

const activeTab = ref('pending')
const selectedInterviewId = ref(null)
const selectedInterview = ref(null)

// 面试数据
const interviews = ref([])
const pendingInterviews = computed(() => 
  interviews.value.filter(i => i.status === 'pending')
)
const ongoingInterviews = computed(() => 
  interviews.value.filter(i => i.status === 'ongoing')
)
const completedInterviews = computed(() => 
  interviews.value.filter(i => i.status === 'completed')
)

// 创建面试相关
const showNewInterviewDialog = ref(false)
const interviewFormRef = ref(null)
const interviewForm = ref({
  candidateId: '',
  scheduledTime: '',
  round: '',
  type: '',
  interviewer: '',
  duration: 60,
  notes: ''
})

const interviewRules = {
  candidateId: [{ required: true, message: '请选择候选人', trigger: 'change' }],
  scheduledTime: [{ required: true, message: '请选择面试时间', trigger: 'change' }],
  round: [{ required: true, message: '请选择面试轮次', trigger: 'change' }],
  type: [{ required: true, message: '请选择面试类型', trigger: 'change' }],
  interviewer: [{ required: true, message: '请输入面试官姓名', trigger: 'blur' }],
  duration: [{ required: true, message: '请输入预计时长', trigger: 'change' }]
}

// 可选候选人列表
const availableCandidates = ref([])

// 题库管理
const showQuestionBankDialog = ref(false)
const questionBankTab = ref('technical') // 此ref不再用于控制tabs，但可能在其他地方仍被引用，暂时保留或后续清理

// 题库管理相关新refs
const qbSearchQuery = ref('')
const qbFilterType = ref('')
const qbFilterDifficulty = ref('')
const bankQuestions = ref([]) // 现在存储当前选中题库集的问题
const qbLoading = ref(false)
const questionDialogContext = ref('interview') // 'interview' 或 'bank'

// 新增：题库集相关
const bankCollections = ref([]) // 初始化为空数组，由onMounted填充
const selectedBankCollectionId = ref(null)

// 面试准备相关
const questionType = ref('')
const activeQuestions = ref([0])
const questionCategories = ref([])

// 面试注意事项
const interviewNotes = ref([
  {
    id: 1,
    type: 'primary',
    icon: 'Star',
    title: '开场准备',
    content: '确保设备正常，环境安静，准备好候选人简历和问题清单'
  },
  {
    id: 2,
    type: 'success',
    icon: 'CircleCheck',
    title: '面试技巧',
    content: '保持友好专业，给予候选人充分表达时间，适时追问深入了解'
  },
  {
    id: 3,
    type: 'warning',
    icon: 'Warning',
    title: '注意事项',
    content: '避免涉及个人隐私、歧视性问题，保持客观公正的评价标准'
  }
])

// 实时面试相关
const interviewTimer = ref(0)
const timerInterval = ref(null)
const isRecording = ref(false)
const currentQuestionIndex = ref(0)
const currentAnswer = ref('')
const aiSuggestions = ref(['能否举个具体的例子？', '这个项目的技术难点是什么？'])
const overallImpression = ref('')
const quickMarks = ref([])

// AI生成问题相关
const generatingQuestions = ref(false)

// 问题编辑相关
const showQuestionDialog = ref(false)
const editingQuestion = ref(null)
const questionForm = ref({
  text: '',
  type: '技术问题',
  difficulty: '中等',
  related_skill: '',
  tips: '',
  expected_answer: '',
  follow_up: '',
  keywords: '', // 新增：关键词，逗号分隔
  // targetSkills: '', // 新增：考察技能点，逗号分隔 (如果上面related_skill不够用)
  // applicability: '' // 新增：适用场景/职位等
})

// 计算属性：所有问题平铺展示 (用于面试准备)
const allQuestions = computed(() => {
  const questions = []
  questionCategories.value.forEach(category => {
    category.questions.forEach(question => {
      questions.push({
        ...question,
        categoryId: category.id,
        categoryName: category.name
      })
    })
  })
  return questions
})

const interviewQuestions = ref([
  {
    id: 1,
    text: '请介绍一下你最近做的一个项目',
    completed: false,
    duration: 0,
    guide: ['项目背景和目标', '技术选型的考虑', '遇到的挑战']
  },
  {
    id: 2,
    text: '你如何进行前端性能优化？',
    completed: false,
    duration: 0,
    guide: ['具体的优化手段', '性能监控方案', '优化效果数据']
  }
])

const currentQuestion = computed(() => 
  interviewQuestions.value[currentQuestionIndex.value] || {}
)

// 评分维度
const scoreDimensions = ref([
  { id: 1, name: '技术能力', score: 0, comment: '' },
  { id: 2, name: '项目经验', score: 0, comment: '' },
  { id: 3, name: '沟通表达', score: 0, comment: '' },
  { id: 4, name: '学习能力', score: 0, comment: '' },
  { id: 5, name: '团队协作', score: 0, comment: '' }
])

// 雷达图实例
const radarChart = ref(null)
let radarChartInstance = null

// 评分图表实例
const scoreChart = ref(null)
let scoreChartInstance = null

// 方法
const selectInterview = async (interview) => {
  selectedInterview.value = interview
  
  // 清空现有问题
  questionCategories.value = []
  
  // 尝试加载已保存的问题
  if (interview.candidateId) {
    try {
      const response = await api.getInterviewQuestions(interview.candidateId)
      if (response.data.status === 200 && response.data.data) {
        const savedData = response.data.data
        
        // 创建保存的问题类别
        const savedCategory = {
          id: 'saved',
          name: '已保存的问题',
          questions: savedData.questions.map((q, index) => ({
            id: `saved-${Date.now()}-${index}`,
            text: q.question || q.text,
            type: q.type || '综合问题',
            difficulty: q.difficulty || '中等',
            selected: false,
            tips: q.evaluation_points || q.tips || '考察候选人的综合能力',
            expected_answer: q.expected_answer,
            follow_up: q.follow_up,
            related_skill: q.related_skill
          }))
        }
        
        questionCategories.value = [savedCategory]
        ElMessage.success('已加载保存的面试问题')
      }
    } catch (error) {
      // 没有找到保存的问题，这是正常的
      console.log('未找到已保存的问题')
    }
  }
}

const startInterview = () => {
  ElMessageBox.confirm(
    '确认开始面试吗？开始后将进入实时辅助模式。',
    '提示',
    {
      confirmButtonText: '开始',
      cancelButtonText: '取消',
      type: 'info'
    }
  ).then(() => {
    // 同步准备阶段的问题到面试进行中
    if (allQuestions.value.length > 0) {
      interviewQuestions.value = allQuestions.value.map((q, index) => ({
        id: q.id || index + 1,
        text: q.text,
        completed: false,
        duration: 0,
        guide: q.follow_up ? [q.follow_up] : [],
        tips: q.tips,
        expected_answer: q.expected_answer,
        type: q.type,
        difficulty: q.difficulty,
        related_skill: q.related_skill
      }))
    }
    
    // 更新面试状态
    selectedInterview.value.status = 'ongoing'
    // 开始计时
    startTimer()
    ElMessage.success('面试已开始')
  })
}

const startTimer = () => {
  interviewTimer.value = 0
  timerInterval.value = setInterval(() => {
    interviewTimer.value++
  }, 1000)
}

const pauseInterview = () => {
  if (timerInterval.value) {
    clearInterval(timerInterval.value)
    timerInterval.value = null
  }
}

const endInterview = () => {
  ElMessageBox.confirm(
    '确认结束面试吗？结束后将生成面试报告。',
    '提示',
    {
      confirmButtonText: '结束',
      cancelButtonText: '继续面试',
      type: 'warning'
    }
  ).then(() => {
    // 停止计时
    if (timerInterval.value) {
      clearInterval(timerInterval.value)
    }
    
    // 生成面试报告数据
    generateInterviewReport()
    
    ElMessage.success('面试已结束，正在生成报告...')
  })
}

const generateInterviewReport = async () => {
  // 模拟生成面试报告
  selectedInterview.value.status = 'completed'
  selectedInterview.value.completedTime = new Date()
  selectedInterview.value.duration = Math.floor(interviewTimer.value / 60)
  selectedInterview.value.score = calculateOverallScore()
  selectedInterview.value.result = getInterviewResult()
  selectedInterview.value.scoreDimensions = scoreDimensions.value
  selectedInterview.value.qaRecords = generateQARecords()
  selectedInterview.value.strengths = ['技术基础扎实', '项目经验丰富', '学习能力强']
  selectedInterview.value.weaknesses = ['系统设计经验不足', '需要加强算法能力']
  selectedInterview.value.overallComments = '候选人整体表现良好，技术能力符合岗位要求'
  selectedInterview.value.recommendation = '建议录用'
  selectedInterview.value.recommendationReason = '技术能力和潜力都很好，符合团队需求'
  
  // 更新日程事件状态
  if (selectedInterview.value.eventData) {
    try {
      const updatedEvent = {
        ...selectedInterview.value.eventData,
        completed: true,
        completedTime: new Date(),
        // 添加面试结果到描述中
        description: `${selectedInterview.value.eventData.description}\n\n面试结果: ${selectedInterview.value.result}\n综合评分: ${selectedInterview.value.score}/10\n建议: ${selectedInterview.value.recommendation}`
      }
      
      await api.updateEvent(selectedInterview.value.id, updatedEvent)
      ElMessage.success('面试记录已同步更新')
    } catch (error) {
      console.error('更新日程事件失败:', error)
      // 不影响面试报告生成
    }
  }
}

const calculateOverallScore = () => {
  const totalScore = scoreDimensions.value.reduce((sum, d) => sum + d.score, 0)
  return Math.round((totalScore / scoreDimensions.value.length) * 2 * 10) / 10
}

const getInterviewResult = () => {
  const score = calculateOverallScore()
  if (score >= 8) return '优秀'
  if (score >= 6) return '良好'
  if (score >= 4) return '一般'
  return '不合格'
}

const generateQARecords = () => {
  // 模拟生成问答记录
  return interviewQuestions.value.map((q, index) => ({
    id: index + 1,
    question: q.text,
    answer: '候选人的回答内容...',
    timestamp: new Date(Date.now() - (interviewQuestions.value.length - index) * 5 * 60 * 1000),
    evaluation: {
      score: Math.floor(Math.random() * 3) + 3,
      label: ['一般', '良好', '优秀'][Math.floor(Math.random() * 3)],
      comment: '回答较为全面'
    }
  }))
}

const formatTimer = (seconds) => {
  const h = Math.floor(seconds / 3600)
  const m = Math.floor((seconds % 3600) / 60)
  const s = seconds % 60
  return `${h.toString().padStart(2, '0')}:${m.toString().padStart(2, '0')}:${s.toString().padStart(2, '0')}`
}

const selectQuestion = (index) => {
  currentQuestionIndex.value = index
}

const saveAnswer = () => {
  // 保存当前问题的回答
  interviewQuestions.value[currentQuestionIndex.value].completed = true
  interviewQuestions.value[currentQuestionIndex.value].answer = currentAnswer.value
  
  // 清空回答
  currentAnswer.value = ''
  
  // 自动跳到下一题
  if (currentQuestionIndex.value < interviewQuestions.value.length - 1) {
    currentQuestionIndex.value++
  }
  
  ElMessage.success('回答已保存')
}

const toggleRecording = () => {
  isRecording.value = !isRecording.value
  if (isRecording.value) {
    ElMessage.success('录音已开始')
  } else {
    ElMessage.info('录音已停止')
  }
}

const addQuestion = () => {
  // 添加追加问题的逻辑
  ElMessage.info('功能开发中')
}

const useSuggestion = (suggestion) => {
  // 使用AI建议的逻辑
  ElMessage.info(`使用建议：${suggestion}`)
}

const viewResume = () => {
  // 查看简历逻辑
  router.push({
    path: '/home2',
    query: { resumeId: selectedInterview.value.candidateId }
  })
}

const exportReport = () => {
  ElMessage.success('报告导出中...')
}

const shareReport = () => {
  ElMessage.success('分享链接已生成')
}

const createInterview = async () => {
  try {
    await interviewFormRef.value.validate()
    
    // 获取候选人信息
    const candidate = availableCandidates.value.find(c => c.id === interviewForm.value.candidateId)
    if (!candidate) {
      ElMessage.error('候选人信息不存在')
      return
    }
    
    // 创建日程事件
    const eventData = {
      title: `面试: ${candidate.name}`,
      date: interviewForm.value.scheduledTime,
      type: 'interview',
      description: `应聘职位: ${candidate.position}\n候选人: ${candidate.name}\n面试轮次: ${interviewForm.value.round}\n面试官: ${interviewForm.value.interviewer}`,
      repeat: 'none',
      priority: 2,
      tags: ['work', 'important'],
      reminder: ['30', '5'],
      // 扩展字段
      candidateId: interviewForm.value.candidateId,
      round: interviewForm.value.round,
      interviewer: interviewForm.value.interviewer,
      duration: interviewForm.value.duration,
      notes: interviewForm.value.notes
    }
    
    const response = await api.createEvent(eventData)
    
    if (response.data.status === 200) {
      ElMessage.success('面试安排创建成功')
      
      // 重新加载面试列表
      await loadInterviews()
      
      showNewInterviewDialog.value = false
      
      // 重置表单
      interviewForm.value = {
        candidateId: '',
        scheduledTime: '',
        round: '',
        type: '',
        interviewer: '',
        duration: 60,
        notes: ''
      }
    } else {
      ElMessage.error(response.data.msg || '创建失败')
    }
  } catch (error) {
    console.error('创建面试失败:', error)
    ElMessage.error('创建失败，请重试')
  }
}

const disabledDate = (date) => {
  return date.getTime() < Date.now() - 86400000
}

// 获取评分类型
const getScoreType = (score) => {
  if (score >= 8) return 'success'
  if (score >= 6) return 'warning'
  return 'danger'
}

const getResultType = (result) => {
  const resultMap = {
    '优秀': 'success',
    '良好': 'success',
    '一般': 'warning',
    '不合格': 'danger'
  }
  return resultMap[result] || 'info'
}

const getEvaluationType = (score) => {
  if (score >= 4) return 'success'
  if (score >= 3) return 'warning'
  return 'danger'
}

const getRecommendationType = (recommendation) => {
  const recommendMap = {
    '强烈推荐': 'success',
    '建议录用': 'success',
    '可以考虑': 'warning',
    '不建议录用': 'danger'
  }
  return recommendMap[recommendation] || 'info'
}

// 初始化图表
const initCharts = () => {
  // 初始化雷达图
  if (radarChart.value) {
    if (radarChartInstance) {
      radarChartInstance.dispose()
    }
    radarChartInstance = echarts.init(radarChart.value)
    
    const radarOption = {
      radar: {
        indicator: [
          { name: '技术能力', max: 5 },
          { name: '项目经验', max: 5 },
          { name: '沟通表达', max: 5 },
          { name: '学习能力', max: 5 },
          { name: '团队协作', max: 5 }
        ]
      },
      series: [{
        type: 'radar',
        data: [{
          value: [4, 4.5, 3.5, 4, 4.2],
          name: '能力评估'
        }]
      }]
    }
    
    radarChartInstance.setOption(radarOption)
  }
  
  // 初始化评分图表
  if (scoreChart.value && selectedInterview.value?.scoreDimensions) {
    if (scoreChartInstance) {
      scoreChartInstance.dispose()
    }
    scoreChartInstance = echarts.init(scoreChart.value)
    
    const scoreOption = {
      xAxis: {
        type: 'category',
        data: selectedInterview.value.scoreDimensions.map(d => d.name)
      },
      yAxis: {
        type: 'value',
        max: 5
      },
      series: [{
        data: selectedInterview.value.scoreDimensions.map(d => d.score),
        type: 'bar',
        itemStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: '#409EFF' },
            { offset: 1, color: '#53a8ff' }
          ])
        }
      }]
    }
    
    scoreChartInstance.setOption(scoreOption)
  }
}

// 获取候选人列表
const fetchCandidates = async () => {
  try {
    const response = await api.getResumeList()
    if (response.data.status === 200) {
      availableCandidates.value = response.data.data
        .filter(r => r.status === 'passed')
        .map(r => ({
          id: r.id,
          name: r.name,
          position: '前端开发工程师' // 这里可以从评估结果中获取
        }))
    }
  } catch (error) {
    console.error('获取候选人列表失败:', error)
  }
}

// 加载面试数据 - 从日程中获取
const loadInterviews = async () => {
  try {
    // 从日程API获取所有事件
    const response = await api.getEvents()
    if (response.data.status === 200) {
      // 筛选出面试类型的事件
      const interviewEvents = response.data.data.filter(event => event.type === 'interview')
      
      // 转换为面试数据格式
      interviews.value = interviewEvents.map(event => {
        // 从描述中解析候选人信息
        const candidateMatch = event.description?.match(/候选人:\s*(.+)/)
        const positionMatch = event.description?.match(/应聘职位:\s*(.+)/)
        
        return {
          id: event.id,
          candidateId: event.candidateId || null,
          candidateName: candidateMatch ? candidateMatch[1] : event.title.replace('面试: ', ''),
          position: positionMatch ? positionMatch[1] : '待定',
          scheduledTime: new Date(event.date),
          round: event.round || '初试',
          type: '技术面试',
          interviewer: event.interviewer || '待定',
          duration: event.duration || 60,
          status: getInterviewStatus(event),
          progress: 0,
          // 保留原始事件数据
          eventData: event
        }
      })
    }
  } catch (error) {
    console.error('获取面试数据失败:', error)
    // 如果获取失败，使用模拟数据
    loadMockInterviews()
  }
}

// 根据事件状态判断面试状态
const getInterviewStatus = (event) => {
  const now = new Date()
  const eventDate = new Date(event.date)
  
  if (event.completed) {
    return 'completed'
  } else if (eventDate > now) {
    return 'pending'
  } else if (eventDate.toDateString() === now.toDateString()) {
    return 'ongoing'
  } else {
    return 'completed'
  }
}

// 加载模拟数据（作为备用）
const loadMockInterviews = () => {
  interviews.value = [
    {
      id: 1,
      candidateId: 1,
      candidateName: '张三',
      position: '前端开发工程师',
      scheduledTime: new Date('2024-03-20 14:00'),
      round: '初试',
      type: '技术面试',
      interviewer: '李经理',
      duration: 60,
      status: 'pending',
      progress: 0
    },
    {
      id: 2,
      candidateId: 2,
      candidateName: '李四',
      position: '全栈开发工程师',
      scheduledTime: new Date('2024-03-19 10:00'),
      round: '复试',
      type: '综合面试',
      interviewer: '王总监',
      duration: 90,
      status: 'completed',
      completedTime: new Date('2024-03-19 11:30'),
      score: 8.5,
      result: '优秀',
      scoreDimensions: [
        { id: 1, name: '技术能力', score: 4.5, comment: '技术基础扎实，框架使用熟练' },
        { id: 2, name: '项目经验', score: 4, comment: '项目经验丰富，能独立完成任务' },
        { id: 3, name: '沟通表达', score: 4.2, comment: '表达清晰，逻辑性强' },
        { id: 4, name: '学习能力', score: 4.5, comment: '学习能力强，对新技术有热情' },
        { id: 5, name: '团队协作', score: 4, comment: '团队意识好，愿意分享' }
      ],
      qaRecords: [],
      strengths: ['技术能力强', '学习热情高', '团队合作好'],
      weaknesses: ['项目管理经验不足', '需要提升系统设计能力'],
      overallComments: '候选人综合素质优秀，技术能力突出，建议进入下一轮面试',
      recommendation: '建议录用',
      recommendationReason: '技术能力和潜力都很好，符合团队需求'
    }
  ]
}

// 生命周期
onMounted(() => {
  loadInterviews()
  fetchCandidates()
  handleRouteParams()
  initializeBankCollectionsData() // 在组件挂载时初始化题库集数据
  
  // 如果有面试列表，自动选择第一个
  setTimeout(() => {
    if (interviews.value.length > 0 && !selectedInterview.value) {
      selectInterview(interviews.value[0])
    }
  }, 500)
})

// 处理路由参数
const handleRouteParams = () => {
  // 如果从日程页面跳转过来，可能带有候选人信息
  if (route.query.candidateId) {
    // 创建新面试
    interviewForm.value.candidateId = parseInt(route.query.candidateId)
    showNewInterviewDialog.value = true
  }
  
  // 如果从简历评估页面跳转过来
  if (route.query.resumeId && route.query.resumeName) {
    // 自动填充候选人信息并打开创建面试对话框
    const resumeId = parseInt(route.query.resumeId)
    const resumeName = route.query.resumeName
    
    // 查找或创建候选人
    const candidate = availableCandidates.value.find(c => c.id === resumeId)
    if (candidate) {
      interviewForm.value.candidateId = resumeId
    } else {
      // 如果候选人列表中没有，临时添加
      availableCandidates.value.push({
        id: resumeId,
        name: resumeName,
        position: route.query.position || '待定'
      })
      interviewForm.value.candidateId = resumeId
    }
    
    showNewInterviewDialog.value = true
  }
  
  // 如果有面试ID，直接选中并显示
  if (route.query.interviewId) {
    const interviewId = parseInt(route.query.interviewId)
    const interview = interviews.value.find(i => i.id === interviewId)
    if (interview) {
      selectInterview(interview)
    }
  }
}

// AI生成面试问题
const generateAIQuestions = async () => {
  if (!selectedInterview.value || !selectedInterview.value.candidateId) {
    ElMessage.warning('请先选择候选人')
    return
  }

  try {
    generatingQuestions.value = true
    
    // 获取候选人的评估结果
    const evaluationResponse = await api.getEvaluationFile(selectedInterview.value.candidateId)
    
    if (evaluationResponse.data.status !== 200 || !evaluationResponse.data.data.length) {
      ElMessage.warning('未找到该候选人的评估结果，请先进行简历评估')
      return
    }

    // 使用最新的评估结果
    const latestEvaluation = evaluationResponse.data.data[evaluationResponse.data.data.length - 1]
    const evaluationResult = latestEvaluation.evaluationResult

    // 构建请求数据
    const requestData = {
      candidateId: selectedInterview.value.candidateId,
      candidateName: selectedInterview.value.candidateName,
      position: selectedInterview.value.position,
      round: selectedInterview.value.round,
      evaluationResult: {
        overall_match_score: evaluationResult.overall_match_score,
        skills_evaluation: evaluationResult.skills_evaluation,
        strengths: evaluationResult.strengths,
        weaknesses: evaluationResult.weaknesses,
        work_experiences: evaluationResult.work_experiences,
        education_info: evaluationResult.education_info,
        interview_suggestions: evaluationResult.interview_suggestions
      }
    }

    // 调用API生成面试问题
    const response = await api.generateInterviewQuestions(requestData)

    if (response.data.status === 200 && response.data.data) {
      // 解析生成的问题
      const generatedQuestions = response.data.data.questions

      // 转换问题格式
      const formattedQuestions = generatedQuestions.map((q, index) => ({
        id: `ai-${Date.now()}-${index}`,
        text: q.question || q.text,
        type: q.type || '综合问题',
        difficulty: q.difficulty || '中等',
        selected: false,
        tips: q.evaluation_points || q.tips || '考察候选人的综合能力',
        expected_answer: q.expected_answer,
        follow_up: q.follow_up,
        related_skill: q.related_skill
      }))

      // 如果已有问题类别，直接替换问题
      if (questionCategories.value.length > 0) {
        questionCategories.value[0].questions = formattedQuestions
        questionCategories.value[0].name = 'AI生成的问题'
      } else {
        // 创建新的类别
        const aiCategory = {
          id: 'ai-generated',
          name: 'AI生成的问题',
          questions: formattedQuestions
        }
        questionCategories.value = [aiCategory]
      }

      ElMessage.success('AI面试问题生成成功')
    } else {
      ElMessage.error(response.data.msg || '生成面试问题失败')
    }
  } catch (error) {
    console.error('生成面试问题失败:', error)
    ElMessage.error('生成面试问题失败，请重试')
  } finally {
    generatingQuestions.value = false
  }
}

// 编辑问题
const editQuestion = (question) => {
  editingQuestion.value = question
  questionForm.value = {
    text: question.text,
    type: question.type || '技术问题',
    difficulty: question.difficulty || '中等',
    related_skill: question.related_skill || '',
    tips: question.tips || '',
    expected_answer: question.expected_answer || '',
    follow_up: question.follow_up || '',
    keywords: question.keywords || '', // 新增：关键词，逗号分隔
    // targetSkills: question.targetSkills || '' // 新增：考察技能点，逗号分隔 (如果上面related_skill不够用)
  }
  questionDialogContext.value = 'interview' // 设置上下文为面试准备
  showQuestionDialog.value = true
}

// 删除问题
const deleteQuestion = async (question) => {
  try {
    await ElMessageBox.confirm(
      '确定要删除这个问题吗？',
      '提示',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    // 找到问题所在的类别并删除
    const category = questionCategories.value.find(cat => cat.id === question.categoryId)
    if (category) {
      const index = category.questions.findIndex(q => q.id === question.id)
      if (index > -1) {
        category.questions.splice(index, 1)
        ElMessage.success('删除成功')
        
        // 同步保存到后端
        await saveQuestionsToBackend()
      }
    }
  } catch (error) {
    // 用户取消删除
  }
}

// 保存问题到后端的通用方法
const saveQuestionsToBackend = async () => {
  if (selectedInterview.value && selectedInterview.value.candidateId) {
    try {
      // 准备所有问题数据
      const allQuestions = []
      questionCategories.value.forEach(category => {
        category.questions.forEach(question => {
          allQuestions.push({
            question: question.text,
            type: question.type,
            difficulty: question.difficulty,
            evaluation_points: question.tips,
            expected_answer: question.expected_answer,
            follow_up: question.follow_up,
            related_skill: question.related_skill
          })
        })
      })
      
      // 保存到后端
      await api.generateInterviewQuestions({
        candidateId: selectedInterview.value.candidateId,
        candidateName: selectedInterview.value.candidateName,
        position: selectedInterview.value.position,
        questions: allQuestions
      })
      
      console.log('问题已同步到后端')
    } catch (error) {
      console.error('保存到后端失败:', error)
    }
  }
}

// 添加新问题
const addNewQuestion = () => {
  editingQuestion.value = null
  questionForm.value = {
    text: '',
    type: '技术问题',
    difficulty: '中等',
    related_skill: '',
    tips: '',
    expected_answer: '',
    follow_up: '',
    keywords: '', // 新增：关键词，逗号分隔
    // targetSkills: '', // 新增：考察技能点，逗号分隔 (如果上面related_skill不够用)
    // applicability: '' // 新增：适用场景/职位等
  }
  questionDialogContext.value = 'interview' // 设置上下文为面试准备
  showQuestionDialog.value = true
}

// 保存问题
const saveQuestion = async () => {
  if (!questionForm.value.text) {
    ElMessage.warning('请输入问题内容')
    return
  }

  if (questionDialogContext.value === 'bank') {
    if (editingQuestion.value && editingQuestion.value.id) { // 编辑题库中的现有问题
      const index = bankQuestions.value.findIndex(bq => bq.id === editingQuestion.value.id)
      if (index !== -1) {
        bankQuestions.value[index] = { 
          ...bankQuestions.value[index], // 保留原有id和其他不在form中的字段
          ...questionForm.value 
        }
        ElMessage.success('题库问题已更新')
      }
    } else { // 向题库添加新问题
      bankQuestions.value.unshift({ 
        id: `bank-${Date.now()}`,
        ...questionForm.value 
      })
      ElMessage.success('新题目已添加到题库')
    }
    // 在实际应用中，此处应调用API保存到后端
  } else { // 'interview' 上下文 - 原有逻辑
    if (editingQuestion.value) {
      // 编辑现有问题 (面试准备区)
      const category = questionCategories.value.find(cat => cat.id === editingQuestion.value.categoryId)
      if (category) {
        const question = category.questions.find(q => q.id === editingQuestion.value.id)
        if (question) {
          Object.assign(question, {
            text: questionForm.value.text,
            type: questionForm.value.type,
            difficulty: questionForm.value.difficulty,
            related_skill: questionForm.value.related_skill,
            tips: questionForm.value.tips,
            expected_answer: questionForm.value.expected_answer,
            follow_up: questionForm.value.follow_up,
            keywords: questionForm.value.keywords, // 从题库同步keywords
            // targetSkills: questionForm.value.targetSkills // 从题库同步targetSkills
          })
        }
      }
      ElMessage.success('问题已更新')
    } else {
      // 添加新问题 (面试准备区)
      let customCategory = questionCategories.value.find(cat => cat.id === 'custom')
      if (!customCategory) {
        customCategory = {
          id: 'custom',
          name: '自定义问题',
          questions: []
        }
        questionCategories.value.push(customCategory)
      }
      customCategory.questions.push({
        id: `custom-${Date.now()}`,
        text: questionForm.value.text,
        type: questionForm.value.type,
        difficulty: questionForm.value.difficulty,
        selected: false,
        tips: questionForm.value.tips,
        expected_answer: questionForm.value.expected_answer,
        follow_up: questionForm.value.follow_up,
        related_skill: questionForm.value.related_skill,
        keywords: questionForm.value.keywords, // 从题库同步keywords
        // targetSkills: questionForm.value.targetSkills // 从题库同步targetSkills
      })
      ElMessage.success('问题已添加')
    }
    // 保存到后端 (面试准备的问题)
    await saveQuestionsToBackend()
  }
  
  showQuestionDialog.value = false
  editingQuestion.value = null // 清理编辑状态
  // questionDialogContext.value = 'interview' // 可在此处重置，或在各自打开对话框时设置
}

// 删除面试记录
const deleteInterview = async (interview) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除 ${interview.candidateName} 的面试记录吗？此操作不可恢复。`,
      '确认删除',
      {
        confirmButtonText: '确定删除',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    // 如果有关联的日程事件，需要删除
    if (interview.eventData && interview.eventData.id) {
      const response = await api.deleteEvent(interview.eventData.id)
      if (response.data.status !== 200) {
        ElMessage.error('删除日程事件失败')
        return
      }
    }
    
    // 从列表中移除
    const index = interviews.value.findIndex(i => i.id === interview.id)
    if (index > -1) {
      interviews.value.splice(index, 1)
    }
    
    // 如果删除的是当前选中的面试，清空选中状态
    if (selectedInterview.value && selectedInterview.value.id === interview.id) {
      selectedInterview.value = null
      selectedInterviewId.value = null
    }
    
    ElMessage.success('面试记录已删除')
  } catch (error) {
    // 用户取消删除
    console.log('取消删除')
  }
}

onUnmounted(() => {
  // 清理定时器
  if (timerInterval.value) {
    clearInterval(timerInterval.value)
  }
  
  // 清理图表实例
  if (radarChartInstance) {
    radarChartInstance.dispose()
  }
  if (scoreChartInstance) {
    scoreChartInstance.dispose()
    }
  // 当题库管理对话框打开时加载数据 - 调整：改为确保数据已在onMounted加载，此处可保留用于其他逻辑或移除
  watch(showQuestionBankDialog, (newValue) => {
    if (newValue) { 
      // 确保selectedBankCollectionId有值，如果bankCollections不为空
      if (bankCollections.value.length > 0 && !selectedBankCollectionId.value) {
        selectedBankCollectionId.value = bankCollections.value[0].id;
      }
      // 如果initializeBankCollectionsData包含异步加载每个集合问题的逻辑，可以在此处按需触发
      // console.log('Question Bank Dialog opened');
    }
  })
})

// 监听窗口大小变化，重新渲染图表
window.addEventListener('resize', () => {
  if (radarChartInstance) {
    radarChartInstance.resize()
  }
  if (scoreChartInstance) {
    scoreChartInstance.resize()
  }
})

// AI生成问题前的题库选择对话框
const openAISourceSelectionDialog = () => {
  selectedAISource.value = 'ai_default' // 重置默认选项
  showSelectAISourceDialog.value = true
}

// 用户选择题库后继续生成问题
const proceedWithAIGeneration = () => {
  showSelectAISourceDialog.value = false
  ElMessage.info(
    `将使用 '${aiSourceOptions.value.find(opt => opt.value === selectedAISource.value)?.label || selectedAISource.value}' 作为AI生成问题的主要参考题库集。实际问题生成仍按现有逻辑处理。`
  )
  // 清空本次RAG参数 - 此部分根据用户最新指示移除
  // ragSearchParams.value = { keywords: '', targetSkills: '' }; 
  generateAIQuestions() // 实际生成逻辑不变，但未来可以把 selectedAISource 传给后端
}

// 新增：将面试退回待处理状态
const revertToPending = () => {
  ElMessageBox.confirm(
    '确定要将此面试退回到待处理状态吗？计时器将停止并重置。',
    '退回确认',
    {
      confirmButtonText: '确定退回',
      cancelButtonText: '取消',
      type: 'warning'
    }
  ).then(() => {
    if (selectedInterview.value && selectedInterview.value.status === 'ongoing') {
      selectedInterview.value.status = 'pending'
      // 停止并重置计时器
      if (timerInterval.value) {
        clearInterval(timerInterval.value)
        timerInterval.value = null
      }
      interviewTimer.value = 0

      // 清空当前回答和评分等进行中状态数据，如果需要的话
      currentAnswer.value = ''
      // scoreDimensions.value.forEach(d => { d.score = 0; d.comment = ''; })
      // overallImpression.value = ''

      ElMessage.success('面试已退回到待处理状态')
    }
  }).catch(() => {
    // 用户取消操作
    ElMessage.info('已取消退回操作')
  })
}

// 题库管理：获取难度标签类型
const getDifficultyTagType = (difficulty) => {
  if (difficulty === '困难') return 'danger'
  if (difficulty === '中等') return 'warning'
  if (difficulty === '简单') return 'success'
  return 'info'
}

// 题库管理：加载题库问题 (模拟)
const initializeBankQuestions = () => {
  qbLoading.value = true
  // 模拟API调用
  setTimeout(() => {
    bankQuestions.value = [
      { id: 'bank-1', text: '请解释一下Vue的响应式原理及其在Vue 3中的变化。', type: '技术问题', difficulty: '中等', related_skill: 'Vue.js', tips: '考察对Vue核心概念的理解', expected_answer: 'Proxy vs Object.defineProperty', follow_up: 'Vue 3性能提升体现在哪些方面？' },
      { id: 'bank-2', text: '描述一个你曾面临过的最大技术挑战，以及你是如何克服它的。', type: '行为问题', difficulty: '中等', related_skill: '问题解决', tips: '考察解决问题能力和韧性', expected_answer: '', follow_up: '从中学到了什么？' },
      { id: 'bank-3', text: '如果一个项目需求不明确，你会如何与产品经理沟通以获取更清晰的需求？', type: '情景问题', difficulty: '简单', related_skill: '沟通能力', tips: '考察沟通和需求分析能力', expected_answer: '', follow_up: '' },
      { id: 'bank-4', text: '什么是RESTful API设计原则？请列举至少三个。', type: '技术问题', difficulty: '简单', related_skill: 'API设计', tips: '', expected_answer: '', follow_up: '' },
      { id: 'bank-5', text: '在敏捷开发中，Sprint Review和Sprint Retrospective的区别是什么？', type: '技术问题', difficulty: '中等', related_skill: '敏捷开发', tips: '', expected_answer: '', follow_up: '' },
    ]
    qbLoading.value = false
  }, 500)
}

// 题库管理：打开添加问题对话框
const openAddQuestionToBankDialog = () => {
  questionDialogContext.value = 'bank'
  editingQuestion.value = null // 确保是添加模式
  questionForm.value = {
    text: '',
    type: '技术问题',
    difficulty: '中等',
    related_skill: '',
    tips: '',
    expected_answer: '',
    follow_up: '',
    keywords: '', // 新增：关键词，逗号分隔
    // targetSkills: '', // 新增：考察技能点，逗号分隔 (如果上面related_skill不够用)
    // applicability: '' // 新增：适用场景/职位等
  }
  showQuestionDialog.value = true
}

// 题库管理：打开编辑问题对话框
const openEditQuestionFromBankDialog = (question) => {
  questionDialogContext.value = 'bank'
  editingQuestion.value = { ...question, collectionId: selectedBankCollectionId.value } // 添加collectionId以备保存时使用
  questionForm.value = {
    text: question.text,
    type: question.type || '技术问题',
    difficulty: question.difficulty || '中等',
    related_skill: question.related_skill || '',
    tips: question.tips || '',
    expected_answer: question.expected_answer || '',
    follow_up: question.follow_up || '',
    keywords: question.keywords || '', // 新增：关键词，逗号分隔
    // targetSkills: question.targetSkills || '' // 新增：考察技能点，逗号分隔 (如果上面related_skill不够用)
  }
  showQuestionDialog.value = true
}

// 题库管理：删除问题 (模拟)
const handleDeleteBankQuestion = async (question) => {
  try {
    await ElMessageBox.confirm(
      `确定要从当前题库集删除问题："${question.text.substring(0, 20)}...\"吗？`,
      '确认删除',
      {
        confirmButtonText: '确定删除',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    const collection = bankCollections.value.find(c => c.id === selectedBankCollectionId.value);
    if (collection) {
      const index = collection.questions.findIndex(bq => bq.id === question.id)
      if (index > -1) {
        collection.questions.splice(index, 1)
        ElMessage.success('问题已从当前题库集删除')
      }
    }
  } catch (error) {
    // 用户取消删除
    ElMessage.info('已取消删除操作')
  }
}

// 计算属性：筛选后的题库问题 (用于题库管理对话框)
const filteredBankQuestions = computed(() => {
  let questionsToFilter = []
  if (selectedBankCollectionId.value) {
    const selectedCollection = bankCollections.value.find(c => c.id === selectedBankCollectionId.value)
    if (selectedCollection) {
      questionsToFilter = selectedCollection.questions
    }
  } else if (bankCollections.value.length > 0) {
    // 默认显示第一个题库集的问题，或者可以显示空状态提示选择题库集
    // 为了演示，我们默认选中第一个
    // selectedBankCollectionId.value = bankCollections.value[0].id 
    // questionsToFilter = bankCollections.value[0].questions
  }
  
  // 应用搜索和筛选
  if (qbSearchQuery.value) {
    const searchTerm = qbSearchQuery.value.toLowerCase()
    questionsToFilter = questionsToFilter.filter(q => 
      q.text.toLowerCase().includes(searchTerm) ||
      (q.type && q.type.toLowerCase().includes(searchTerm)) ||
      (q.related_skill && q.related_skill.toLowerCase().includes(searchTerm))
    )
  }
  if (qbFilterType.value) {
    questionsToFilter = questionsToFilter.filter(q => q.type === qbFilterType.value)
  }
  if (qbFilterDifficulty.value) {
    questionsToFilter = questionsToFilter.filter(q => q.difficulty === qbFilterDifficulty.value)
  }
  return questionsToFilter
})

// 题库管理：当选择的题库集变化时
const handleBankCollectionSelect = (collectionId) => {
  selectedBankCollectionId.value = collectionId;
  // qbLoading.value = true; // 可选：如果每个题库集的问题是异步加载的，则显示加载状态
  // 实际应用中，这里可能会触发API调用来获取该题库集的问题
  // setTimeout(() => { qbLoading.value = false; }, 300); // 模拟加载
  console.log("Selected bank collection:", collectionId)
}

// 题库管理：加载题库问题 (模拟，现在是加载所有预设题库集的模拟问题)
const initializeBankCollectionsData = () => {
  console.log('Attempting to initialize bankCollectionsData');
  const initialCollections = [
    { 
      id: 'collection-frontend-junior', 
      name: '前端工程师 - 初级题库', 
      questions: [
        { id: `bank-collection-frontend-junior-1`, text: '请解释HTML中的盒模型。', type: '技术问题', difficulty: '简单', related_skill: 'HTML/CSS', tips: '标准盒模型与IE盒模型', expected_answer: '', follow_up: '', keywords: 'html,css,盒模型,box model', targetSkills: 'HTML基础,CSS布局' },
        { id: `bank-collection-frontend-junior-2`, text: '什么是闭包？它在JavaScript中的应用场景有哪些？', type: '技术问题', difficulty: '中等', related_skill: 'JavaScript', tips: '', expected_answer: '', follow_up: '', keywords: 'javascript,闭包,closure,作用域', targetSkills: 'JavaScript高级,函数式编程' },
      ]
    },
    {
      id: 'collection-java-senior', 
      name: 'Java后端 - 高级题库', 
      questions: [
        { id: `bank-collection-java-senior-1`, text: '请详细解释Java的垃圾回收机制 (GC)。', type: '技术问题', difficulty: '困难', related_skill: 'JVM', tips: '', expected_answer: '', follow_up: '', keywords: 'java,jvm,gc,垃圾回收', targetSkills: 'JVM底层,性能优化' },
        { id: `bank-collection-java-senior-2`, text: 'Spring框架的核心特性是什么？', type: '技术问题', difficulty: '中等', related_skill: 'Spring', tips: 'IOC, AOP', expected_answer: '', follow_up: '', keywords: 'java,spring,ioc,aop,框架', targetSkills: 'Spring核心,企业级开发' },
      ]
    },
    {
      id: 'collection-pm-behavioral', 
      name: '产品经理 - 行为面试题库', 
      questions: [
        { id: `bank-collection-pm-behavioral-1`, text: '请描述一个你推动跨部门合作并成功交付项目的经历。', type: '行为问题', difficulty: '中等', related_skill: '沟通协作', tips: '', expected_answer: '', follow_up: '', keywords: '沟通,协作,项目管理,团队合作', targetSkills: '沟通能力,领导力' },
      ]
    }
    // 根据用户要求移除 '我的自定义题库A'
  ];
  bankCollections.value = initialCollections;
  console.log('bankCollections.value after explicit set:', JSON.parse(JSON.stringify(bankCollections.value)));

  // 默认选中第一个题库集（如果存在），这部分逻辑可以保留在 watch(showQuestionBankDialog) 或此处
  if (bankCollections.value.length > 0 && !selectedBankCollectionId.value) {
    selectedBankCollectionId.value = bankCollections.value[0].id;
  }
  qbLoading.value = false; // 确保 qbLoading 被设置，即使它在这里可能不是主要用途
}

// 当题库管理对话框打开时加载数据
watch(showQuestionBankDialog, (newValue) => {
  if (newValue) { 
    // 每次打开都重新确保数据初始化和默认选中（或可以根据需求调整此逻辑）
    if(bankCollections.value.some(c => c.questions.length === 0)) { // 如果有题库集还没有模拟问题数据
      initializeBankCollectionsData();
    } else if (bankCollections.value.length > 0 && !selectedBankCollectionId.value) {
      // 如果数据已加载，但没有选中项，则默认选中第一个
      selectedBankCollectionId.value = bankCollections.value[0].id;
    }
  }
})
</script>

<style scoped>
.interview-container {
  height: 100vh;
  background-color: #f5f7fa;
}

.interview-header {
  background-color: #fff;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 20px;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 20px;
}

.page-title {
  margin: 0;
  font-size: 20px;
  color: #303133;
}

.header-right {
  display: flex;
  gap: 12px;
}

.main-container {
  height: calc(100vh - 60px);
}

.interview-aside {
  background-color: #fff;
  border-right: 1px solid #e6e6e6;
}

.aside-header {
  padding: 20px;
  border-bottom: 1px solid #ebeef5;
}

.search-input {
  margin-top: 12px;
}

.interview-list {
  height: calc(100% - 120px);
  padding: 16px;
}

.interview-tabs :deep(.el-tabs__header) {
  margin-bottom: 16px;
}

.interview-item {
  margin-bottom: 12px;
  cursor: pointer;
}

.interview-item.active .el-card {
  border-color: var(--el-color-primary);
}

.interview-card {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  position: relative;
}

.candidate-info {
  flex: 1;
}

.info-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
}

.candidate-info h3 {
  margin: 0;
  font-size: 16px;
  color: #303133;
}

.position {
  margin: 0 0 8px;
  font-size: 14px;
  color: #606266;
}

.schedule-time,
.complete-time {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 12px;
  color: #909399;
}

.interview-meta {
  display: flex;
  flex-direction: column;
  gap: 8px;
  align-items: flex-end;
}

.progress-info {
  margin-top: 8px;
}

.duration {
  font-size: 12px;
  color: #909399;
  margin-top: 4px;
}

.score-preview {
  text-align: center;
  margin-top: 8px;
}

.score-label {
  display: block;
  font-size: 12px;
  color: #909399;
}

.score-value {
  font-size: 18px;
  font-weight: bold;
  color: #303133;
}

.delete-action {
  position: absolute;
  top: 12px;
  right: 12px;
  opacity: 0;
  transition: opacity 0.3s;
}

.interview-item:hover .delete-action {
  opacity: 1;
}

.interview-main {
  padding: 20px;
  background-color: #f5f7fa;
}

/* 面试准备样式 */
.interview-prepare {
  background-color: #fff;
  padding: 24px;
  border-radius: 4px;
}

.prepare-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.prepare-header h2 {
  margin: 0;
  color: #303133;
}

.candidate-card,
.skills-radar-card {
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.candidate-detail {
  padding: 16px 0;
}

.radar-container {
  height: 300px;
}

.questions-card {
  margin-bottom: 20px;
}

.questions-card .card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  width: 100%;
}

.question-filters {
  display: flex;
  gap: 12px;
  align-items: center;
}

.question-category {
  padding: 0 16px;
}

.question-item {
  padding: 16px;
  border: 1px solid #ebeef5;
  border-radius: 4px;
  margin-bottom: 12px;
  background-color: #f5f7fa; /* Added for consistency */
  transition: all 0.3s;
}

.question-item:hover {
  background-color: #ecf5ff;
  transform: translateY(-1px);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.question-content {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  margin-bottom: 8px;
  position: relative;
}

.question-text {
  flex: 1;
  font-size: 14px;
  line-height: 1.6;
  color: #303133;
  padding-right: 80px;
}

.question-meta {
  display: flex;
  gap: 8px;
  margin-top: 4px;
  flex-wrap: wrap;
}

.question-tips {
  margin-top: 8px;
  padding: 8px 12px;
  background-color: #f0f9ff;
  border-left: 3px solid #409eff;
  border-radius: 4px;
}

.tips-label {
  display: flex;
  align-items: center;
  gap: 4px;
  margin: 0 0 4px;
  color: #409eff;
  font-weight: 500;
  font-size: 13px;
}

.tips-content {
  margin: 0;
  color: #606266;
  font-size: 13px;
  line-height: 1.5;
}

.question-expected {
  margin-top: 8px;
  padding: 8px 12px;
  background-color: #f0f9ff; /* Corrected for consistency, was #f0f9ff before, making it like tips */
  border-left: 3px solid #67c23a;
  border-radius: 4px;
}

.expected-label {
  display: flex;
  align-items: center;
  gap: 4px;
  margin: 0 0 4px;
  color: #67c23a;
  font-weight: 500;
  font-size: 13px;
}

.expected-content {
  margin: 0;
  color: #606266;
  font-size: 13px;
  line-height: 1.5;
}

.question-followup {
  margin-top: 8px;
  padding: 8px 12px;
  background-color: #fef0f0;
  border-left: 3px solid #e6a23c;
  border-radius: 4px;
}

.followup-label {
  display: flex;
  align-items: center;
  gap: 4px;
  margin: 0 0 4px;
  color: #e6a23c;
  font-weight: 500;
  font-size: 13px;
}

.followup-content {
  margin: 0;
  color: #606266;
  font-size: 13px;
  line-height: 1.5;
}

.notes-card {
  margin-bottom: 20px;
}

/* 实时面试样式 */
.interview-ongoing {
  background-color: #fff;
  padding: 24px;
  border-radius: 4px;
}

.ongoing-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  padding-bottom: 16px;
  border-bottom: 1px solid #ebeef5;
}

.header-info {
  display: flex;
  align-items: center;
  gap: 24px;
}

.header-info h2 {
  margin: 0;
  color: #303133;
}

.timer {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 20px;
  font-weight: bold;
  color: var(--el-color-primary);
}

.header-actions {
  display: flex;
  gap: 12px;
}

.ongoing-content {
  height: calc(100vh - 240px);
}

.questions-panel,
.record-panel,
.scoring-panel {
  height: 100%;
  display: flex;
  flex-direction: column;
}

.questions-timeline {
  flex: 1;
  overflow: hidden; /* Changed from overflow-y: auto; to allow el-scrollbar to manage scrolling */
  padding: 16px;
}

.timeline-item {
  display: flex;
  gap: 12px;
  padding: 12px;
  margin-bottom: 12px;
  border-radius: 4px;
  cursor: pointer;
  transition: all 0.3s;
  border: 1px solid transparent; /* Added for smooth transition with active state */
}

.timeline-item:hover {
  background-color: #f5f7fa;
}

.timeline-item.active {
  background-color: #e6f4ff;
  border-color: var(--el-color-primary);
}

.timeline-marker {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background-color: #ebeef5;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: bold;
  color: #606266;
  flex-shrink: 0;
}

.timeline-item.active .timeline-marker {
  background-color: var(--el-color-primary);
  color: #fff;
}

.timeline-item.completed .timeline-marker {
  background-color: var(--el-color-success);
  color: #fff;
}

.timeline-content {
  flex: 1;
}

.question-title {
  margin: 0 0 8px;
  font-size: 14px;
  color: #303133;
}

.question-brief-info {
  display: flex;
  gap: 8px;
  margin-bottom: 4px;
}

.question-status {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: 4px; /* Added for spacing */
}

.question-time {
  font-size: 12px;
  color: #909399;
}

.questions-actions {
  padding: 16px;
  border-top: 1px solid #ebeef5;
}

.panel-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.current-question {
  padding: 20px;
  background-color: #f5f7fa;
  border-radius: 4px;
  margin-bottom: 20px;
}

.current-question h3 {
  margin: 0 0 12px;
  color: #303133;
}

.current-question .question-text {
  font-size: 16px;
  line-height: 1.6;
  color: #303133;
  margin-bottom: 16px;
}

.question-info-tags {
  display: flex;
  gap: 8px;
  margin-bottom: 12px;
}

.current-question .question-tips,
.current-question .question-expected {
  margin-top: 8px;
  padding: 8px 12px;
  border-radius: 4px;
}

.current-question .question-tips {
  background-color: #f0f9ff;
  border-left: 3px solid #409eff;
}

.current-question .question-expected {
  background-color: #f0f9ff; /* Consistent background */
  border-left: 3px solid #67c23a;
}

.question-guide {
  margin-top: 16px;
  padding: 12px;
  background-color: #fff; /* Changed for contrast */
  border: 1px solid #ebeef5; /* Added border */
  border-radius: 4px;
}

.guide-label {
  display: flex;
  align-items: center;
  gap: 4px;
  margin: 0 0 8px;
  font-size: 14px;
  color: #606266;
}

.guide-list {
  margin: 0;
  padding-left: 20px;
  color: #606266;
}

.guide-list li {
  margin-bottom: 4px;
}

.answer-record {
  padding: 20px;
}

.answer-record h4 {
  margin: 0 0 12px;
  color: #303133;
}

.ai-suggestions {
  margin-top: 16px;
  padding: 12px;
  background-color: #f0f9ff;
  border-radius: 4px;
}

.suggestions-label {
  display: flex;
  align-items: center;
  gap: 4px;
  margin: 0 0 8px;
  font-size: 14px;
  color: var(--el-color-primary);
}

.suggestions-list {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.suggestion-tag {
  cursor: pointer;
  transition: all 0.3s;
}

.suggestion-tag:hover {
  transform: translateY(-2px);
}

.record-footer {
  padding: 16px 20px;
  border-top: 1px solid #ebeef5;
  display: flex;
  justify-content: flex-end;
}

.scoring-content {
  padding: 16px;
}

.score-dimension {
  margin-bottom: 20px;
}

.dimension-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.dimension-name {
  font-size: 14px;
  color: #303133;
  font-weight: 500;
}

.overall-impression {
  margin-top: 20px;
  padding-top: 20px;
  border-top: 1px solid #ebeef5;
}

.overall-impression h4 {
  margin: 0 0 12px;
  color: #303133;
}

/* 面试报告样式 */
.interview-report {
  background-color: #fff;
  padding: 24px;
  border-radius: 4px;
}

.report-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.report-header h2 {
  margin: 0;
  color: #303133;
}

.report-actions {
  display: flex;
  gap: 12px;
}

.report-summary {
  margin-bottom: 20px;
}

.score-detail-card,
.score-breakdown {
  margin-bottom: 20px;
}

.score-chart {
  height: 300px;
}

.breakdown-list {
  padding: 16px;
}

.breakdown-item {
  margin-bottom: 20px;
  padding-bottom: 20px;
  border-bottom: 1px solid #ebeef5;
}

.breakdown-item:last-child {
  border-bottom: none;
}

.breakdown-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.dimension-comment {
  margin: 0;
  font-size: 14px;
  color: #606266;
}

.qa-record {
  margin-bottom: 20px;
}

.qa-item {
  padding: 16px;
  background-color: #f5f7fa;
  border-radius: 4px;
}

.qa-question {
  display: flex;
  align-items: center;
  gap: 8px;
  margin: 0 0 12px;
  color: #303133;
}

.qa-answer {
  margin-bottom: 12px;
  padding: 12px;
  background-color: #fff;
  border-radius: 4px;
  border: 1px solid #e0e0e0; /* Added for clarity */
}

.qa-answer p {
  margin: 0;
  color: #606266;
}

.qa-evaluation {
  display: flex;
  align-items: center;
  gap: 12px;
}

.evaluation-comment {
  font-size: 14px;
  color: #606266;
}

.interviewer-comments {
  margin-bottom: 20px;
}

.comments-content {
  padding: 20px;
}

.strengths,
.weaknesses {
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

.overall-comments {
  margin-bottom: 24px;
}

.overall-comments h4 {
  margin: 0 0 12px;
  color: #303133;
}

.overall-comments p {
  margin: 0;
  color: #606266;
  line-height: 1.6;
}

.recommendation {
  padding: 20px;
  background-color: #f5f7fa;
  border-radius: 4px;
}

.recommendation h4 {
  margin: 0 0 12px;
  color: #303133;
}

.recommendation-reason {
  margin: 12px 0 0;
  color: #606266;
}

/* 对话框样式 */
.unit {
  margin-left: 8px;
  color: #909399;
}

.questions-list { /* Used in Interview Prepare section */
  flex: 1;
  overflow-y: auto;
  padding: 0px; /* Reduced padding as items have their own */
}

.questions-container { /* Used in Interview Prepare section */
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.add-question-container {
  display: flex;
  justify-content: center;
  padding: 20px 0; /* Adjusted padding */
  margin-top: 0px; /* Removed extra margin */
}

.add-question-btn {
  width: 200px;
}

.rate-text {
  margin-left: 12px;
  color: #606266;
  font-size: 14px;
}

.quick-marks {
  color: #606266;
  font-size: 14px;
}

/* Styles for the new Question Bank Dialog */
.question-bank-main-content {
  padding: 10px;
}

.qb-controls {
  margin-bottom: 20px;
  display: flex;
  gap: 10px;
  align-items: center;
}

.qb-controls .el-input { /* More specific selector */
  width: 300px;
}

.qb-controls .el-select { /* More specific selector */
  width: 150px;
}

.qb-controls .el-button { /* More specific selector */
  margin-left: auto;
}

</style> 
import axios from "../utils/requests.js"
import base from "./base.js"


const api = {
  /**
   * 登录
   */
  getLogin(params) {
    return axios.post(`${base.baseUrl}${base.login}`, params)
   },
  getRegister(params) {
    return axios.post(`${base.baseUrl}${base.register}`, params)
  },
  
  /**
   * 职位相关接口
   */
  // 创建新职位
  createPosition(params) {
    return axios.post(`${base.baseUrl}${base.positions}`, params)
  },

  // 获取职位列表
  getPositions() {
    return axios.get(`${base.baseUrl}${base.positions}`)
  },

  // 删除职位
  deletePosition(id) {
    return axios.delete(`${base.baseUrl}${base.positions}/${id}`)
  },

  /**
   * 简历相关接口
   */
  // 获取简历列表
  getResumeList() {
    return axios.get(`${base.baseUrl}/resume/list/`)
  },

  // 上传简历
  uploadResume(formData) {
    return axios.post(`${base.baseUrl}/resume/upload/`, formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
  },

  // 下载简历
  downloadResume(resumeId) {
    return axios.get(`${base.baseUrl}/resume/download/${resumeId}/`)
  },

  // 分析简历
  evaluateResume(resumeId) {
    return axios.post(`${base.baseUrl}/resume/evaluate/`, {
      resumeId: resumeId
    })
  },

  // 简历初筛
  screenResume(data) {
    return axios.post(`${base.baseUrl}/resume/screen/`, data)
  },

  // 保存初筛结果
  saveScreeningResult(resumeId, screeningResult) {
    return axios.post(`${base.baseUrl}/resume/save_screening_result/`, {
      resume_id: resumeId,
      screening_result: screeningResult
    })
  },

  // 根据职位模板评估简历
  evaluateResumeWithPosition(resumeId, positionId) {
    return axios.post(`${base.baseUrl}/resume/evaluate_with_position/`, {
      resumeId,
      positionId
    })
  },

  // 根据多个职位模板评估简历
  evaluateResumeWithPositions(resumeId, positionIds) {
    return axios.post(`${base.baseUrl}/resume/evaluate_with_positions/`, {
      resumeId,
      positionIds
    })
  },

  // 获取事件列表
  getEvents() {
    return axios.get(`${base.baseUrl}/schedule/events`)
  },
  
  // 创建事件
  createEvent(data) {
    return axios.post(`${base.baseUrl}/schedule/events`, data)
  },
  
  // 更新事件
  updateEvent(id, data) {
    return axios.put(`${base.baseUrl}/schedule/events/${id}`, data)
  },
  
  // 删除事件
  deleteEvent(id) {
    return axios.delete(`${base.baseUrl}/schedule/events/${id}`)
  },

  // 更新简历状态
  updateResumeStatus(data) {
    return axios.put(`${base.baseUrl}/resume/${data.resumeId}/status`, {
      status: data.status,
      screeningResult: data.screeningResult
    })
  },

  // 获取简历详情
  getResumeDetail(resumeId) {
    return axios.get(`${base.baseUrl}/resume/${resumeId}`)
  },

  // 删除简历
  deleteResume(data) {
    return axios.delete(`${base.baseUrl}/resume/${data.resumeId}`)
  },

  /**
   * 评估结果文件相关接口
   */
  // 保存评估结果到文件
  saveEvaluationFile(resumeId, templateIds, evaluationResult) {
    return axios.post(`${base.baseUrl}/resume/save-evaluation-file`, {
      resumeId,
      templateIds,
      evaluationResult
    })
  },

  // 获取保存的评估结果
  getEvaluationFile(resumeId, templateIds = '') {
    const params = templateIds ? `?templateIds=${templateIds}` : ''
    return axios.get(`${base.baseUrl}/resume/get-evaluation-file/${resumeId}${params}`)
  },

  // 检查是否存在评估结果
  checkEvaluationExists(resumeId) {
    return axios.get(`${base.baseUrl}/resume/check-evaluation-exists/${resumeId}`)
  },

  /**
   * 面试相关接口
   */
  // 生成面试问题
  generateInterviewQuestions(data) {
    return axios.post(`${base.baseUrl}/interview/generate-questions`, data)
  },

  // 获取已保存的面试问题
  getInterviewQuestions(candidateId) {
    return axios.get(`${base.baseUrl}/interview/questions/${candidateId}`)
  }
}


export default api

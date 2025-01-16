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
  }
}


export default api

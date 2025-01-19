import axios from "axios"
import router from "@/router/index.js"

const errorHandle = (status,info) =>{
  switch(status){
    case 400:
      console.log("语义错误");
      break;
    case 401:
      console.log("服务器认证失败");
      break;
    case 403:
      console.log("服务器请求拒绝执行");
      break;
    case 404:
      console.log("请检查网路请求地址");
      break;
    case 500:
      console.log("服务器发生意外");
      break;
    case 502:
      console.log("服务器无响应");
      break;
    default:
      console.log(info);
      break;
   }
}
/**
 * 创建Axios对象
 */
const instance = axios.create({
  timeout: 300000,
})


instance.interceptors.request.use(
  config => {
    let token = sessionStorage.getItem("token")
    if(token){
      config.headers.token = token
    }
    return config
  }
)

instance.interceptors.response.use(
  response => {
    if (response.data && response.data.status === 401) {
      console.log("token无效，跳转到登录页")
      sessionStorage.removeItem("token")
      router.push("/login")
      return Promise.reject(response)
    }
    
    if (response.status === 200) {
      return Promise.resolve(response)
    } else {
      return Promise.reject(response)
    }
  },
  error => {
    const { response } = error;
    if (response) {
      errorHandle(response.status, response.data?.msg || response.statusText || '请求错误')
      if (response.status === 401 || (response.data && response.data.status === 401)) {
        console.log("token无效或过期")
        sessionStorage.removeItem("token")
        router.push("/login")
      }
      return Promise.reject(response)
    } else {
      console.log("网络请求被中断了")
      return Promise.reject(error)
    }
  }
)

export default instance


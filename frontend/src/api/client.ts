// Axios 实例：自动注入 JWT（Authorization: Bearer），401 时登出并跳回 /login
import axios from 'axios'

const client = axios.create({
  baseURL: '/api/v1',
  timeout: 120000,
})

client.interceptors.request.use((config) => {
  const token = localStorage.getItem('ld_token')
  if (token) {
    config.headers = config.headers ?? {}
    ;(config.headers as Record<string, string>).Authorization = `Bearer ${token}`
  }
  return config
})

client.interceptors.response.use(
  (resp) => resp,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('ld_token')
      localStorage.removeItem('ld_user_id')
      localStorage.removeItem('ld_role')
      if (window.location.pathname !== '/login') {
        window.location.href = '/login'
      }
    }
    return Promise.reject(error)
  },
)

export default client

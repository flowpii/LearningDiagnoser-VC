// 登录 / 注册 / 当前用户接口（对应后端 /api/v1/auth/*）
import client from './client'

export interface LoginResponse {
  access_token: string
  token_type: string
  expires_in: number
  role: string
  user_id: string
}

export const authApi = {
  async login(username: string, password: string): Promise<LoginResponse> {
    const { data } = await client.post<LoginResponse>('/auth/login', { username, password })
    return data
  },
  async register(username: string, email: string, password: string): Promise<{ user_id: string }> {
    const { data } = await client.post('/auth/register', { username, email, password })
    return data
  },
  async me(): Promise<{ user_id: string; role: string; tenant_id: string }> {
    const { data } = await client.get('/auth/me')
    return data
  },
}

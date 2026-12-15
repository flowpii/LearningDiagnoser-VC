// Pinia auth store：token / user_id / role，落 localStorage 供刷新后恢复
import { defineStore } from 'pinia'
import { authApi } from '../api/auth'

interface AuthState {
  token: string
  userId: string
  role: string
}

export const useAuthStore = defineStore('auth', {
  state: (): AuthState => ({
    token: localStorage.getItem('ld_token') || '',
    userId: localStorage.getItem('ld_user_id') || '',
    role: localStorage.getItem('ld_role') || '',
  }),
  getters: {
    isLoggedIn: (state) => Boolean(state.token),
  },
  actions: {
    async login(username: string, password: string) {
      const res = await authApi.login(username, password)
      this.token = res.access_token
      this.userId = res.user_id
      this.role = res.role
      localStorage.setItem('ld_token', res.access_token)
      localStorage.setItem('ld_user_id', res.user_id)
      localStorage.setItem('ld_role', res.role)
    },
    logout() {
      this.token = ''
      this.userId = ''
      this.role = ''
      localStorage.removeItem('ld_token')
      localStorage.removeItem('ld_user_id')
      localStorage.removeItem('ld_role')
    },
  },
})

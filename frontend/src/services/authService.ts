// ai-interview-coach/frontend/src/services/authService.ts
import api, { saveTokens, clearTokens } from './api'
import type { TokenResponse, User } from '@/types'

export interface RegisterPayload {
  email: string
  username: string
  full_name: string
  password: string
}

export interface LoginPayload {
  email: string
  password: string
}

export const authService = {
  register: (payload: RegisterPayload) =>
    api.post<User>('/auth/register', payload).then((r) => r.data),

  login: async (payload: LoginPayload): Promise<TokenResponse> => {
    const { data } = await api.post<TokenResponse>('/auth/login', payload)
    saveTokens(data.access_token, data.refresh_token)
    return data
  },

  logout: () => {
    clearTokens()
    return api.post('/auth/logout')
  },

  me: () => api.get<User>('/auth/me').then((r) => r.data),
}

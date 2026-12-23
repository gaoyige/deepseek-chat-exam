import { create } from 'zustand'
import { apiClient, TOKEN_KEY } from '../api/client'

interface User {
  id: number
  username: string
  email: string
}

interface AuthState {
  token: string | null
  user: User | null
  login: (username: string, password: string) => Promise<void>
  register: (username: string, email: string, password: string) => Promise<void>
  logout: () => void
  restore: () => Promise<void>
}

export const useAuth = create<AuthState>((set) => ({
  token: localStorage.getItem(TOKEN_KEY),
  user: null,

  async login(username, password) {
    const { data } = await apiClient.post('/api/auth/login', { username, password })
    localStorage.setItem(TOKEN_KEY, data.access_token)
    set({ token: data.access_token })
    const me = await apiClient.get('/api/auth/me')
    set({ user: me.data })
  },

  async register(username, email, password) {
    await apiClient.post('/api/auth/register', { username, email, password })
  },

  logout() {
    localStorage.removeItem(TOKEN_KEY)
    set({ token: null, user: null })
  },

  async restore() {
    const token = localStorage.getItem(TOKEN_KEY)
    if (!token) return
    try {
      const me = await apiClient.get('/api/auth/me')
      set({ token, user: me.data })
    } catch {
      localStorage.removeItem(TOKEN_KEY)
      set({ token: null, user: null })
    }
  },
}))

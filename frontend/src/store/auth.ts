import { create } from 'zustand'

import { clearToken, getToken } from '@/lib/apiClient'
import { login as apiLogin } from '@/lib/dataService'

interface AuthState {
  loggedIn: boolean
  login: (password: string) => Promise<void>
  logout: () => void
}

export const useAuth = create<AuthState>((set) => ({
  loggedIn: !!getToken(),
  login: async (password) => {
    await apiLogin(password)
    set({ loggedIn: true })
  },
  logout: () => {
    clearToken()
    set({ loggedIn: false })
  },
}))

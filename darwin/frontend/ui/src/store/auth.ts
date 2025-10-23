import { create } from 'zustand'
import { persist } from 'zustand/middleware'

interface AuthState {
  token: string | null
  user: string | null
  isAuthenticated: boolean
  login: (token: string, user: string) => void
  logout: () => void
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set, get) => ({
      token: null,
      user: null,
      isAuthenticated: false,
      login: (token, user) => {
        // Set cookie for middleware
        document.cookie = `darwin_token=${token}; path=/; max-age=${60 * 60 * 24 * 30}`
        set({ token, user, isAuthenticated: true })
      },
      logout: () => {
        // Clear cookie
        document.cookie = 'darwin_token=; path=/; max-age=0'
        localStorage.removeItem('token')
        localStorage.removeItem('user')
        set({ token: null, user: null, isAuthenticated: false })
      }
    }),
    {
      name: 'auth-storage'
    }
  )
)

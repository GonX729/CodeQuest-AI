import { create } from 'zustand'
import { persist, createJSONStorage } from 'zustand/middleware'
import type { User, AuthTokens } from '../types'
import { api } from '../api/client'

interface AuthState {
  user: User | null
  tokens: AuthTokens | null
  isAuthenticated: boolean
  isLoading: boolean
  error: string | null
  
  // Actions
  login: (email: string, password: string) => Promise<void>
  register: (email: string, username: string, password: string) => Promise<void>
  logout: () => void
  refreshToken: () => Promise<void>
  updateUser: (user: Partial<User>) => void
  clearError: () => void
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set, get) => ({
      user: null,
      tokens: null,
      isAuthenticated: false,
      isLoading: false,
      error: null,
      
      login: async (email: string, password: string) => {
        set({ isLoading: true, error: null })
        
        try {
          // Backend expects JSON: { email, password }
          const response = await api.post('/api/v1/auth/login', {
            email,
            password,
          })
          const auth = response.data as { user: User; tokens: AuthTokens }
          const tokens: AuthTokens = auth.tokens
          
          // Set auth header for subsequent requests
          api.defaults.headers.common['Authorization'] = `Bearer ${tokens.access_token}`
          
          // Use user from auth response when available; fallback to /users/me
          const user: User = auth.user ?? (await api.get('/api/v1/users/me')).data
          
          set({
            tokens,
            user,
            isAuthenticated: true,
            isLoading: false,
          })
        } catch (error: any) {
          set({
            error: error.response?.data?.detail || 'Login failed',
            isLoading: false,
          })
          throw error
        }
      },
      
      register: async (email: string, username: string, password: string) => {
        set({ isLoading: true, error: null })
        
        try {
          // Backend requires confirm_password and returns tokens + user
          const response = await api.post('/api/v1/auth/register', {
            email,
            username,
            password,
            confirm_password: password,
          })
          const auth = response.data as { user: User; tokens: AuthTokens }
          const tokens: AuthTokens = auth.tokens
          const user: User = auth.user
          
          // Set auth header and persist state
          api.defaults.headers.common['Authorization'] = `Bearer ${tokens.access_token}`
          set({ tokens, user, isAuthenticated: true, isLoading: false })
        } catch (error: any) {
          set({
            error: error.response?.data?.detail || 'Registration failed',
            isLoading: false,
          })
          throw error
        }
      },
      
      logout: () => {
        // Clear auth header
        delete api.defaults.headers.common['Authorization']
        
        // Call logout endpoint (optional, for token blacklisting)
        api.post('/api/v1/auth/logout').catch(() => {})
        
        set({
          user: null,
          tokens: null,
          isAuthenticated: false,
        })
      },
      
      refreshToken: async () => {
        const { tokens } = get()
        
        if (!tokens?.refresh_token) {
          get().logout()
          return
        }
        
        try {
          const response = await api.post('/api/v1/auth/refresh', {
            refresh_token: tokens.refresh_token,
          })
          
          const newTokens: AuthTokens = response.data
          
          api.defaults.headers.common['Authorization'] = `Bearer ${newTokens.access_token}`
          
          set({ tokens: newTokens })
        } catch (error) {
          get().logout()
        }
      },
      
      updateUser: (userData: Partial<User>) => {
        const { user } = get()
        if (user) {
          set({ user: { ...user, ...userData } })
        }
      },
      
      clearError: () => set({ error: null }),
    }),
    {
      name: 'codequest-auth',
      storage: createJSONStorage(() => localStorage),
      partialize: (state) => ({
        tokens: state.tokens,
        user: state.user,
        isAuthenticated: state.isAuthenticated,
      }),
      onRehydrateStorage: () => (state) => {
        // Restore auth header on rehydration
        if (state?.tokens?.access_token) {
          api.defaults.headers.common['Authorization'] = `Bearer ${state.tokens.access_token}`
        }
      },
    }
  )
)

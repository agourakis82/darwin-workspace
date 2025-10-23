"use client"

import { useState, useEffect } from 'react'

export interface User {
  id: string
  username: string
  name: string
  email: string
  role: 'admin' | 'researcher' | 'guest'
  avatar?: string
  permissions: string[]
}

interface AuthState {
  user: User | null
  isAuthenticated: boolean
  isLoading: boolean
}

export interface LoginData {
  username: string
  password: string
}

export interface RegisterData {
  name: string
  email: string
  password: string
  role?: 'researcher' | 'guest'
}

export interface AuthResult {
  success: boolean
  error?: string
  user?: User
}

export const useAuth = () => {
  const [authState, setAuthState] = useState<AuthState>({
    user: null,
    isAuthenticated: false,
    isLoading: true
  })

  // Check for existing session on mount
  useEffect(() => {
    const checkAuth = async () => {
      try {
        const token = typeof window !== 'undefined' ? localStorage.getItem('darwin_token') : null

        if (!token) {
          setAuthState({
            user: null,
            isAuthenticated: false,
            isLoading: false
          })
          return
        }

        try {
          const response = await fetch('/api/auth/me', {
            headers: {
              Authorization: `Bearer ${token}`,
            }
          })

          if (response.ok) {
            const data = await response.json()
            setAuthState({
              user: data.user,
              isAuthenticated: true,
              isLoading: false
            })
            return
          }
        } catch (error) {
          console.error('Auth check failed:', error)
        }

        localStorage.removeItem('darwin_token')
        setAuthState({
          user: null,
          isAuthenticated: false,
          isLoading: false
        })
      } catch (error) {
        console.error('Auth check failed:', error)
        setAuthState({
          user: null,
          isAuthenticated: false,
          isLoading: false
        })
      }
    }

    checkAuth()
  }, [])

  const login = async (data: LoginData): Promise<AuthResult> => {
    try {
      setAuthState(prev => ({ ...prev, isLoading: true }))
      
      const response = await fetch('/api/auth/login', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(data)
      })

      const result = await response.json()

      if (response.ok && result.success) {
        localStorage.setItem('darwin_token', result.access_token)

        setAuthState({
          user: result.user,
          isAuthenticated: true,
          isLoading: false
        })

        return { success: true, user: result.user }
      }

      localStorage.removeItem('darwin_token')
      setAuthState(prev => ({
        ...prev,
        isAuthenticated: false,
        isLoading: false
      }))

      return {
        success: false,
        error: result?.detail || 'Credenciais inválidas'
      }
    } catch (error) {
      setAuthState(prev => ({ ...prev, isLoading: false }))
      return { success: false, error: 'Erro de autenticação' }
    }
  }

  const register = async (data: RegisterData): Promise<AuthResult> => {
    setAuthState(prev => ({ ...prev, isLoading: false }))
    return {
      success: false,
      error: 'Registro de novos usuários não está disponível',
    }
  }

  const logout = async (): Promise<void> => {
    try {
      // Call logout API to invalidate token on server
      await fetch('/api/auth/logout', {
        method: 'POST',
        headers: {
          Authorization: `Bearer ${localStorage.getItem('darwin_token')}`,
        }
      })
    } catch (error) {
      console.error('Logout API call failed:', error)
    } finally {
      localStorage.removeItem('darwin_token')
      setAuthState({
        user: null,
        isAuthenticated: false,
        isLoading: false
      })
    }
  }

  const updateProfile = async (updates: Partial<User>): Promise<AuthResult> => {
    try {
      if (!authState.user) {
        return { success: false, error: 'No user logged in' }
      }

      const updatedUser = { ...authState.user, ...updates }
      
      setAuthState(prev => ({
        ...prev,
        user: updatedUser
      }))

      return { success: true, user: updatedUser }
    } catch (error) {
      return { success: false, error: 'Profile update failed' }
    }
  }

  return {
    user: authState.user,
    isAuthenticated: authState.isAuthenticated,
    isLoading: authState.isLoading,
    login,
    register,
    logout,
    updateProfile
  }
}

export default useAuth

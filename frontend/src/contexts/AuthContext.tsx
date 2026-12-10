import React, { createContext, useContext, useState, useEffect, useCallback, ReactNode } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { api, authApi } from '../services/api'
import type { User, LoginRequest, RegisterRequest, Token, UserProfile } from '../types/auth'

interface AuthContextType {
  user: UserProfile | null
  token: string | null
  refreshToken: string | null
  isAuthenticated: boolean
  isLoading: boolean
  login: (credentials: LoginRequest) => Promise<void>
  register: (data: RegisterRequest) => Promise<void>
  logout: (allDevices?: boolean) => Promise<void>
  refreshAccessToken: () => Promise<void>
  updateProfile: (data: Partial<UserProfile>) => Promise<void>
  changePassword: (currentPassword: string, newPassword: string) => Promise<void>
}

const AuthContext = createContext<AuthContextType | undefined>(undefined)

export function AuthProvider({ children }: { children: ReactNode }) {
  const [token, setToken] = useState<string | null>(() => localStorage.getItem('access_token'))
  const [refreshToken, setRefreshToken] = useState<string | null>(() => localStorage.getItem('refresh_token'))
  const queryClient = useQueryClient()

  const { data: user, isLoading, refetch } = useQuery({
    queryKey: ['user', 'profile'],
    queryFn: () => authApi.getProfile(),
    enabled: !!token,
    retry: false,
    staleTime: 1000 * 60 * 10,
  })

  const loginMutation = useMutation({
    mutationFn: authApi.login,
    onSuccess: (data: Token) => {
      setToken(data.access_token)
      setRefreshToken(data.refresh_token)
      localStorage.setItem('access_token', data.access_token)
      localStorage.setItem('refresh_token', data.refresh_token)
      queryClient.invalidateQueries({ queryKey: ['user'] })
    },
  })

  const registerMutation = useMutation({
    mutationFn: authApi.register,
  })

  const logoutMutation = useMutation({
    mutationFn: (allDevices: boolean) => authApi.logout(allDevices),
    onSuccess: () => {
      clearAuth()
    },
  })

  const refreshMutation = useMutation({
    mutationFn: authApi.refreshToken,
    onSuccess: (data: Token) => {
      setToken(data.access_token)
      setRefreshToken(data.refresh_token)
      localStorage.setItem('access_token', data.access_token)
      localStorage.setItem('refresh_token', data.refresh_token)
    },
    onError: () => {
      clearAuth()
    },
  })

  const clearAuth = useCallback(() => {
    setToken(null)
    setRefreshToken(null)
    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
    queryClient.clear()
  }, [queryClient])

  const login = useCallback(async (credentials: LoginRequest) => {
    await loginMutation.mutateAsync(credentials)
  }, [loginMutation])

  const register = useCallback(async (data: RegisterRequest) => {
    await registerMutation.mutateAsync(data)
  }, [registerMutation])

  const logout = useCallback(async (allDevices = false) => {
    await logoutMutation.mutateAsync(allDevices)
  }, [logoutMutation])

  const refreshAccessToken = useCallback(async () => {
    if (refreshToken) {
      await refreshMutation.mutateAsync()
    }
  }, [refreshToken, refreshMutation])

  const updateProfile = useCallback(async (data: Partial<UserProfile>) => {
    await authApi.updateProfile(data)
    await refetch()
  }, [refetch])

  const changePassword = useCallback(async (currentPassword: string, newPassword: string) => {
    await authApi.changePassword(currentPassword, newPassword)
  }, [])

  // Set auth header for all API calls
  useEffect(() => {
    if (token) {
      api.defaults.headers.common['Authorization'] = `Bearer ${token}`
    } else {
      delete api.defaults.headers.common['Authorization']
    }
  }, [token])

  // Auto-refresh token before expiry
  useEffect(() => {
    if (!token) return

    const interval = setInterval(async () => {
      try {
        await refreshAccessToken()
      } catch {
        clearAuth()
      }
    }, 1000 * 60 * 25) // Every 25 minutes (token expires in 30)

    return () => clearInterval(interval)
  }, [token, refreshAccessToken, clearAuth])

  return (
    <AuthContext.Provider value={{
      user: user || null,
      token,
      refreshToken,
      isAuthenticated: !!token && !!user,
      isLoading: isLoading || loginMutation.isPending || registerMutation.isPending,
      login,
      register,
      logout,
      refreshAccessToken,
      updateProfile,
      changePassword,
    }}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  const context = useContext(AuthContext)
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider')
  }
  return context
}
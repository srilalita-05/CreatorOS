import React, { createContext, useCallback, useContext, useEffect, useState } from 'react'
import { apiClient, TOKEN_STORAGE_KEY } from '../services/api'
import type { TokenResponse, User } from '../types/api'

interface AuthContextValue {
  user: User | null
  loading: boolean
  login: (email: string, password: string) => Promise<User>
  register: (email: string, fullName: string, password: string) => Promise<User>
  setSessionFromToken: (data: TokenResponse) => void
  refreshUser: () => Promise<User | null>
  logout: () => Promise<void>
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined)

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null)
  const [loading, setLoading] = useState<boolean>(true)

  const refreshUser = useCallback(async () => {
    const token = localStorage.getItem(TOKEN_STORAGE_KEY)
    if (!token) {
      setUser(null)
      setLoading(false)
      return null
    }
    try {
      const res = await apiClient.get<User>('/auth/me')
      setUser(res.data)
      return res.data
    } catch {
      localStorage.removeItem(TOKEN_STORAGE_KEY)
      setUser(null)
      return null
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    void refreshUser()
  }, [refreshUser])

  const setSessionFromToken = useCallback((data: TokenResponse) => {
    localStorage.setItem(TOKEN_STORAGE_KEY, data.access_token)
    setUser(data.user)
  }, [])

  const login = useCallback(
    async (email: string, password: string) => {
      const res = await apiClient.post<TokenResponse>('/auth/login', { email, password })
      setSessionFromToken(res.data)
      return res.data.user
    },
    [setSessionFromToken]
  )

  const register = useCallback(
    async (email: string, fullName: string, password: string) => {
      const res = await apiClient.post<TokenResponse>('/auth/register', {
        email,
        full_name: fullName,
        password,
      })
      setSessionFromToken(res.data)
      return res.data.user
    },
    [setSessionFromToken]
  )

  const logout = useCallback(async () => {
    try {
      if (localStorage.getItem(TOKEN_STORAGE_KEY)) {
        await apiClient.post('/auth/logout')
      }
    } catch {
      // Clear local session regardless of server logout network state
    } finally {
      localStorage.removeItem(TOKEN_STORAGE_KEY)
      setUser(null)
    }
  }, [])

  return (
    <AuthContext.Provider
      value={{ user, loading, login, register, setSessionFromToken, refreshUser, logout }}
    >
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error('useAuth must be used within AuthProvider')
  return ctx
}

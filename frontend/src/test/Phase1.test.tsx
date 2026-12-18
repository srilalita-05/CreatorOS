import '@testing-library/jest-dom/vitest'
import { describe, it, expect, vi } from 'vitest'
import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { AuthPage } from '../pages/AuthPage'
import { ToastProvider } from '../contexts/ToastContext'
import { AuthProvider } from '../contexts/AuthContext'

vi.mock('../services/api', () => ({
  TOKEN_STORAGE_KEY: 'creatoros_access_token',
  apiClient: {
    get: vi.fn().mockRejectedValue(new Error('No token')),
    post: vi.fn(),
    put: vi.fn(),
  },
  extractApiError: (err: unknown, fallback = 'Error') =>
    err instanceof Error ? err.message : fallback,
}))

describe('Phase 1 Auth & Layout', () => {
  it('renders CreatorOS AI auth page with sign in and register tabs', () => {
    render(
      <ToastProvider>
        <AuthProvider>
          <MemoryRouter>
            <AuthPage />
          </MemoryRouter>
        </AuthProvider>
      </ToastProvider>
    )
    expect(screen.getByRole('heading', { level: 1 })).toHaveTextContent(/CreatorOS/i)
    expect(screen.getByRole('button', { name: /Register/i })).toBeInTheDocument()
    expect(screen.getByLabelText(/Email Address/i)).toBeInTheDocument()
  })
})

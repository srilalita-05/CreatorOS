import { Navigate, useLocation } from 'react-router-dom'
import { useAuth } from '../contexts/AuthContext'

export function ProtectedRoute({ children }: { children: React.ReactNode }) {
  const { user, loading } = useAuth()
  const location = useLocation()

  if (loading) {
    return (
      <div className="creator-bg flex min-h-[100dvh] items-center justify-center">
        <div className="glass-panel flex items-center gap-3 rounded-2xl px-6 py-4 text-sm text-slate-300">
          <span className="h-3 w-3 animate-pulse rounded-full bg-indigo-400" />
          Restoring CreatorOS workspace…
        </div>
      </div>
    )
  }

  if (!user) {
    return <Navigate to="/auth" state={{ from: location.pathname }} replace />
  }

  return <>{children}</>
}

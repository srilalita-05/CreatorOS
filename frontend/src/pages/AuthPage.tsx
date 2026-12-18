import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { motion } from 'framer-motion'
import { ArrowRight, BrainCircuit, Lock, Mail, PlayCircle, Sparkles, User as UserIcon } from 'lucide-react'
import { useAuth } from '../contexts/AuthContext'
import { useToast } from '../contexts/ToastContext'
import { apiClient, extractApiError } from '../services/api'
import type { TokenResponse } from '../types/api'

export function AuthPage() {
  const [mode, setMode] = useState<'login' | 'register'>('login')
  const [email, setEmail] = useState('')
  const [fullName, setFullName] = useState('')
  const [password, setPassword] = useState('')
  const [submitting, setSubmitting] = useState(false)
  const [demoLoading, setDemoLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const { login, register, setSessionFromToken } = useAuth()
  const { showToast } = useToast()
  const navigate = useNavigate()

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError(null)
    setSubmitting(true)
    try {
      const user =
        mode === 'login'
          ? await login(email, password)
          : await register(email, fullName, password)
      showToast(
        mode === 'login' ? `Welcome back, ${user.full_name}` : 'Creator account created',
        'success'
      )
      navigate(user.onboarding_completed ? '/dashboard' : '/onboarding')
    } catch (err) {
      const msg = extractApiError(err, 'Authentication failed')
      setError(msg)
      showToast(msg, 'error')
    } finally {
      setSubmitting(false)
    }
  }

  const handleDemoLogin = async () => {
    setError(null)
    setDemoLoading(true)
    try {
      const res = await apiClient.post<TokenResponse>('/demo/login')
      setSessionFromToken(res.data)
      showToast('Signed into Demo Creator workspace (TechWithKiran)', 'success')
      navigate('/dashboard')
    } catch (err) {
      const msg = extractApiError(err, 'Could not start demo session')
      setError(msg)
      showToast(msg, 'error')
    } finally {
      setDemoLoading(false)
    }
  }

  return (
    <div className="creator-bg flex min-h-[100dvh] items-center justify-center p-4 sm:p-6">
      <div className="grid w-full max-w-5xl items-center gap-8 lg:grid-cols-2">
        <motion.section
          initial={{ opacity: 0, y: 12 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.35 }}
          className="space-y-6"
        >
          <div className="inline-flex items-center gap-2 rounded-full border border-indigo-500/30 bg-indigo-500/10 px-3.5 py-1.5 text-xs font-medium text-indigo-300">
            <Sparkles className="h-3.5 w-3.5" aria-hidden="true" />
            Memory-Powered Autonomous Creator OS
          </div>
          <h1 className="text-4xl font-extrabold tracking-tight text-white sm:text-5xl">
            CreatorOS <span className="bg-gradient-to-r from-indigo-400 via-blue-400 to-violet-400 bg-clip-text text-transparent">AI</span>
          </h1>
          <p className="max-w-[54ch] text-base leading-relaxed text-slate-300">
            Your AI creator partner that learns and grows with you. Persistent Hindsight memory
            combined with Google Gemini multi-agent orchestration so your AI stops forgetting your voice,
            audience, and creative lessons.
          </p>

          <div className="grid gap-3 sm:grid-cols-2">
            <div className="glass-panel-subtle rounded-2xl p-4">
              <div className="text-xs font-semibold text-indigo-300">Hindsight Memory</div>
              <p className="mt-1 text-xs leading-relaxed text-slate-400">
                Isolated per-creator memory banks retain preferences, rejected topics, and feedback lessons across sessions.
              </p>
            </div>
            <div className="glass-panel-subtle rounded-2xl p-4">
              <div className="text-xs font-semibold text-blue-300">Gemini Multi-Agent Core</div>
              <p className="mt-1 text-xs leading-relaxed text-slate-400">
                Coordinated research, strategy, script writing, brand-voice check, and platform adaptation agents.
              </p>
            </div>
          </div>

          <button
            type="button"
            onClick={handleDemoLogin}
            disabled={demoLoading}
            className="inline-flex items-center gap-2.5 rounded-2xl border border-violet-500/40 bg-violet-500/15 px-5 py-3 text-sm font-semibold text-violet-100 transition-colors hover:bg-violet-500/25 disabled:opacity-60"
          >
            <PlayCircle className="h-5 w-5 text-violet-300" aria-hidden="true" />
            {demoLoading ? 'Loading Demo Workspace…' : 'Launch Live Hackathon Demo Account'}
          </button>
        </motion.section>

        <motion.section
          initial={{ opacity: 0, y: 12 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.35, delay: 0.08 }}
          className="glass-panel rounded-3xl p-6 sm:p-8"
        >
          <div className="mb-6 flex items-center justify-between">
            <div className="flex items-center gap-2.5">
              <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-indigo-500 to-violet-600 text-white">
                <BrainCircuit className="h-5 w-5" aria-hidden="true" />
              </div>
              <div>
                <h2 className="text-lg font-bold text-white">
                  {mode === 'login' ? 'Sign in to CreatorOS' : 'Create Creator Account'}
                </h2>
                <p className="text-xs text-slate-400">
                  {mode === 'login' ? 'Access your memory-powered workspace' : 'Start your creator profile'}
                </p>
              </div>
            </div>
          </div>

          <div className="mb-6 grid grid-cols-2 rounded-xl border border-slate-800 bg-slate-950/60 p-1">
            <button
              type="button"
              onClick={() => {
                setMode('login')
                setError(null)
              }}
              className={`rounded-lg py-2 text-xs font-semibold transition-colors ${
                mode === 'login' ? 'bg-indigo-600 text-white' : 'text-slate-400 hover:text-white'
              }`}
            >
              Sign In
            </button>
            <button
              type="button"
              onClick={() => {
                setMode('register')
                setError(null)
              }}
              className={`rounded-lg py-2 text-xs font-semibold transition-colors ${
                mode === 'register' ? 'bg-indigo-600 text-white' : 'text-slate-400 hover:text-white'
              }`}
            >
              Register
            </button>
          </div>

          {error && (
            <div
              role="alert"
              className="mb-4 rounded-xl border border-rose-500/40 bg-rose-500/10 px-4 py-3 text-xs text-rose-200"
            >
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-4">
            {mode === 'register' && (
              <div>
                <label htmlFor="full-name" className="mb-1.5 block text-xs font-medium text-slate-300">
                  Full Name
                </label>
                <div className="relative">
                  <UserIcon className="pointer-events-none absolute left-3 top-2.5 h-4 w-4 text-slate-400" aria-hidden="true" />
                  <input
                    id="full-name"
                    name="full_name"
                    type="text"
                    required
                    autoComplete="name"
                    value={fullName}
                    onChange={(e) => setFullName(e.target.value)}
                    placeholder="Kiran Rao"
                    className="w-full rounded-xl border border-slate-700/80 bg-slate-950/70 py-2.5 pl-10 pr-3 text-sm text-white placeholder:text-slate-500 focus-visible:border-indigo-400 focus-visible:ring-2 focus-visible:ring-indigo-500/40"
                  />
                </div>
              </div>
            )}

            <div>
              <label htmlFor="email" className="mb-1.5 block text-xs font-medium text-slate-300">
                Email Address
              </label>
              <div className="relative">
                <Mail className="pointer-events-none absolute left-3 top-2.5 h-4 w-4 text-slate-400" aria-hidden="true" />
                <input
                  id="email"
                  name="email"
                  type="email"
                  required
                  spellCheck={false}
                  autoComplete="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="you@creatoros.ai"
                  className="w-full rounded-xl border border-slate-700/80 bg-slate-950/70 py-2.5 pl-10 pr-3 text-sm text-white placeholder:text-slate-500 focus-visible:border-indigo-400 focus-visible:ring-2 focus-visible:ring-indigo-500/40"
                />
              </div>
            </div>

            <div>
              <label htmlFor="password" className="mb-1.5 block text-xs font-medium text-slate-300">
                Password {mode === 'register' && <span className="text-slate-500">(min 8 chars)</span>}
              </label>
              <div className="relative">
                <Lock className="pointer-events-none absolute left-3 top-2.5 h-4 w-4 text-slate-400" aria-hidden="true" />
                <input
                  id="password"
                  name="password"
                  type="password"
                  required
                  minLength={mode === 'register' ? 8 : 1}
                  autoComplete={mode === 'login' ? 'current-password' : 'new-password'}
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="••••••••"
                  className="w-full rounded-xl border border-slate-700/80 bg-slate-950/70 py-2.5 pl-10 pr-3 text-sm text-white placeholder:text-slate-500 focus-visible:border-indigo-400 focus-visible:ring-2 focus-visible:ring-indigo-500/40"
                />
              </div>
            </div>

            <button
              type="submit"
              disabled={submitting}
              className="flex w-full items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-indigo-600 via-blue-600 to-violet-600 px-4 py-2.5 text-sm font-semibold text-white shadow-lg shadow-indigo-600/25 transition-opacity hover:opacity-95 disabled:opacity-60 focus-visible:ring-2 focus-visible:ring-indigo-400"
            >
              <span>{submitting ? 'Authenticating…' : mode === 'login' ? 'Sign In' : 'Create Account'}</span>
              <ArrowRight className="h-4 w-4" aria-hidden="true" />
            </button>
          </form>
        </motion.section>
      </div>
    </div>
  )
}

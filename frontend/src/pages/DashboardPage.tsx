import { useCallback, useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import {
  Activity,
  AlertCircle,
  Bot,
  Brain,
  CalendarDays,
  Cpu,
  FileText,
  Lightbulb,
  RotateCcw,
  SlidersHorizontal,
  Sparkles,
  Video,
  Wand2,
} from 'lucide-react'
import { useAuth } from '../contexts/AuthContext'
import { useToast } from '../contexts/ToastContext'
import { apiClient, extractApiError } from '../services/api'
import type { DashboardOverviewResponse, TokenResponse } from '../types/api'

export function DashboardPage() {
  const { setSessionFromToken } = useAuth()
  const { showToast } = useToast()
  const [data, setData] = useState<DashboardOverviewResponse | null>(null)
  const [loading, setLoading] = useState(true)
  const [resetting, setResetting] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const loadDashboard = useCallback(async () => {
    setLoading(true)
    setError(null)
    try {
      const res = await apiClient.get<DashboardOverviewResponse>('/dashboard')
      setData(res.data)
    } catch (err) {
      setError(extractApiError(err, 'Failed to load dashboard'))
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    void loadDashboard()
  }, [loadDashboard])

  const handleResetDemo = async () => {
    setResetting(true)
    try {
      const res = await apiClient.post<TokenResponse>('/demo/reset')
      setSessionFromToken(res.data)
      showToast('Demo creator account reset to clean initial state.', 'success')
      await loadDashboard()
    } catch (err) {
      showToast(extractApiError(err, 'Failed to reset demo workspace'), 'error')
    } finally {
      setResetting(false)
    }
  }

  if (loading) {
    return (
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {[1, 2, 3, 4, 5, 6].map((i) => (
          <div key={i} className="glass-panel h-40 animate-pulse rounded-2xl p-6" />
        ))}
      </div>
    )
  }

  if (error || !data) {
    return (
      <div className="glass-panel flex items-center gap-3 rounded-2xl border-rose-500/40 p-6 text-sm text-rose-200">
        <AlertCircle className="h-5 w-5 shrink-0 text-rose-400" aria-hidden="true" />
        {error || 'Unable to load dashboard data.'}
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Welcome Banner + Quick Actions */}
      <motion.section
        initial={{ opacity: 0, y: 8 }}
        animate={{ opacity: 1, y: 0 }}
        className="glass-panel relative overflow-hidden rounded-3xl p-6 sm:p-8"
      >
        <div className="flex flex-col justify-between gap-6 lg:flex-row lg:items-center">
          <div className="space-y-2">
            <div className="inline-flex items-center gap-2 rounded-full border border-indigo-500/30 bg-indigo-500/10 px-3 py-1 text-xs font-medium text-indigo-300">
              <Sparkles className="h-3.5 w-3.5" aria-hidden="true" />
              Your creator agent is learning about you and helping you grow
            </div>
            <h1 className="text-2xl font-bold text-white sm:text-3xl">
              Welcome back, {data.profile_summary?.creator_name || data.user_full_name}
            </h1>
            <p className="max-w-[65ch] text-sm text-slate-300">
              {data.profile_summary
                ? `Active in ${data.profile_summary.niche} (${data.profile_summary.preferred_language}) across ${data.profile_summary.main_platforms.join(', ')}.`
                : 'Complete creator onboarding to calibrate your Hindsight memory bank and specialized agents.'}
            </p>
          </div>

          <div className="flex flex-wrap gap-2.5">
            <Link
              to="/studio"
              className="inline-flex items-center gap-2 rounded-xl bg-gradient-to-r from-indigo-600 to-violet-600 px-4 py-2.5 text-xs font-semibold text-white shadow-lg shadow-indigo-600/25 hover:opacity-95"
            >
              <Wand2 className="h-4 w-4" aria-hidden="true" />
              Open AI Studio
            </Link>
            <Link
              to="/memory"
              className="inline-flex items-center gap-2 rounded-xl border border-indigo-500/40 bg-indigo-500/15 px-4 py-2.5 text-xs font-semibold text-indigo-100 hover:bg-indigo-500/25"
            >
              <Brain className="h-4 w-4" aria-hidden="true" />
              Before/After Memory Proof
            </Link>
            <Link
              to="/video"
              className="inline-flex items-center gap-2 rounded-xl border border-slate-700 bg-slate-900/70 px-4 py-2.5 text-xs font-semibold text-slate-200 hover:bg-slate-800"
            >
              <Video className="h-4 w-4" aria-hidden="true" />
              Video Studio
            </Link>
            <Link
              to="/onboarding"
              className="inline-flex items-center gap-2 rounded-xl border border-slate-700 bg-slate-900/70 px-4 py-2.5 text-xs font-semibold text-slate-200 hover:bg-slate-800"
            >
              <SlidersHorizontal className="h-4 w-4" aria-hidden="true" />
              {data.profile_summary ? 'Edit Profile' : 'Onboarding'}
            </Link>
            {data.is_demo && (
              <button
                type="button"
                onClick={handleResetDemo}
                disabled={resetting}
                className="inline-flex items-center gap-1.5 rounded-xl border border-violet-500/40 bg-violet-500/15 px-3.5 py-2.5 text-xs font-semibold text-violet-200 hover:bg-violet-500/25 disabled:opacity-50"
              >
                <RotateCcw className="h-3.5 w-3.5" aria-hidden="true" />
                {resetting ? 'Resetting…' : 'Reset Demo'}
              </button>
            )}
          </div>
        </div>
      </motion.section>

      {/* Top Status Cards */}
      <section className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <Link to="/memory" className="glass-panel rounded-2xl p-5 transition-colors hover:border-indigo-500/45">
          <div className="flex items-center justify-between text-xs text-slate-400">
            <span>Hindsight Memory</span>
            <Brain className="h-4 w-4 text-indigo-400" aria-hidden="true" />
          </div>
          <div className="mt-2 text-sm font-semibold text-white">{data.memory_status.status_label}</div>
          <div className="mt-1 truncate font-mono text-[11px] text-indigo-300">
            Bank: {data.memory_status.bank_id}
          </div>
          <div className="mt-2 text-xs text-slate-400 tabular-nums">
            {data.memory_status.total_events_logged} logged · {data.memory_status.synced_hindsight_events} synced
          </div>
        </Link>

        <Link to="/agents" className="glass-panel rounded-2xl p-5 transition-colors hover:border-blue-500/45">
          <div className="flex items-center justify-between text-xs text-slate-400">
            <span>Gemini Inference Engine</span>
            <Cpu className="h-4 w-4 text-blue-400" aria-hidden="true" />
          </div>
          <div className="mt-2 text-sm font-semibold text-white">
            {data.integrations.gemini_configured ? 'Key Configured' : 'Needs GEMINI_API_KEY'}
          </div>
          <div className="mt-1 truncate font-mono text-[11px] text-blue-300">
            Model: {data.integrations.gemini_model}
          </div>
          <div className="mt-2 text-xs text-slate-400 tabular-nums">
            {data.usage_summary.tokens_used.toLocaleString()} tokens used
          </div>
        </Link>

        <Link to="/analytics" className="glass-panel rounded-2xl p-5 transition-colors hover:border-violet-500/45">
          <div className="flex items-center justify-between text-xs text-slate-400">
            <span>Workspace Usage</span>
            <Activity className="h-4 w-4 text-violet-400" aria-hidden="true" />
          </div>
          <div className="mt-2 text-lg font-bold text-white tabular-nums">
            {data.usage_summary.monthly_ai_runs_used} / {data.usage_summary.monthly_ai_runs_limit}
          </div>
          <div className="mt-1 text-xs text-slate-400">Plan: {data.usage_summary.plan_name}</div>
          <div className="mt-2 text-xs text-slate-400 tabular-nums">
            {data.usage_summary.videos_processed} videos analyzed
          </div>
        </Link>

        <Link to="/onboarding" className="glass-panel rounded-2xl p-5 transition-colors hover:border-emerald-500/45">
          <div className="flex items-center justify-between text-xs text-slate-400">
            <span>Creator Voice Profile</span>
            <SlidersHorizontal className="h-4 w-4 text-emerald-400" aria-hidden="true" />
          </div>
          <div className="mt-2 truncate text-sm font-semibold text-white">
            {data.profile_summary ? data.profile_summary.content_tone : 'Not configured yet'}
          </div>
          <div className="mt-1 text-xs text-slate-400">
            Cadence: {data.profile_summary?.posting_frequency || '—'}
          </div>
          <div className="mt-2 text-xs text-indigo-300">
            FFmpeg: {data.integrations.ffmpeg_available ? 'Ready' : 'Transcript fallback mode'}
          </div>
        </Link>
      </section>

      {/* Main Grid */}
      <section className="grid gap-6 lg:grid-cols-2">
        <div className="glass-panel rounded-2xl p-6">
          <div className="mb-4 flex items-center justify-between">
            <h2 className="flex items-center gap-2 text-base font-semibold text-white">
              <Lightbulb className="h-4 w-4 text-amber-400" aria-hidden="true" />
              Recommended Content Ideas
            </h2>
            <Link to="/studio" className="text-xs font-medium text-indigo-300 hover:underline">
              Generate more →
            </Link>
          </div>
          {data.recommended_ideas.length === 0 ? (
            <div className="rounded-xl border border-dashed border-slate-700/80 p-6 text-center text-xs text-slate-400">
              No ideas generated yet. Open AI Content Studio to run the Research & Strategy agents.
            </div>
          ) : (
            <ul className="space-y-3">
              {data.recommended_ideas.map((idea) => (
                <li key={idea.id} className="glass-panel-subtle rounded-xl p-3.5">
                  <div className="flex items-start justify-between gap-2">
                    <span className="text-sm font-semibold text-white">{idea.title}</span>
                    <span className="shrink-0 rounded-full bg-indigo-500/20 px-2 py-0.5 text-[10px] font-medium text-indigo-200">
                      {idea.platform}
                    </span>
                  </div>
                  <p className="mt-1 text-xs text-slate-400">{idea.relevance_explanation}</p>
                  {idea.memory_used_summary && (
                    <div className="mt-2 text-[11px] text-indigo-300">
                      Memory: {idea.memory_used_summary}
                    </div>
                  )}
                </li>
              ))}
            </ul>
          )}
        </div>

        <div className="glass-panel rounded-2xl p-6">
          <div className="mb-4 flex items-center justify-between">
            <h2 className="flex items-center gap-2 text-base font-semibold text-white">
              <CalendarDays className="h-4 w-4 text-blue-400" aria-hidden="true" />
              Upcoming Content Schedule
            </h2>
            <Link to="/calendar" className="text-xs font-medium text-indigo-300 hover:underline">
              Open Calendar →
            </Link>
          </div>
          {data.upcoming_schedule.length === 0 ? (
            <div className="rounded-xl border border-dashed border-slate-700/80 p-6 text-center text-xs text-slate-400">
              Your internal content calendar is empty. Schedule drafts from Content Library or Calendar.
            </div>
          ) : (
            <ul className="space-y-3">
              {data.upcoming_schedule.map((item) => (
                <li key={item.id} className="glass-panel-subtle flex items-center justify-between gap-3 rounded-xl p-3.5">
                  <div className="min-w-0">
                    <div className="truncate text-sm font-medium text-white">{item.title}</div>
                    <div className="mt-0.5 text-xs text-slate-400">
                      {item.platform} · {new Date(item.scheduled_for).toLocaleDateString()}
                    </div>
                  </div>
                  <span className="shrink-0 rounded-full border border-slate-700 px-2.5 py-0.5 text-[10px] font-medium text-slate-300">
                    {item.lifecycle_status}
                  </span>
                </li>
              ))}
            </ul>
          )}
        </div>

        <div className="glass-panel rounded-2xl p-6">
          <div className="mb-4 flex items-center justify-between">
            <h2 className="flex items-center gap-2 text-base font-semibold text-white">
              <Bot className="h-4 w-4 text-violet-400" aria-hidden="true" />
              Recent Agent Activity
            </h2>
            <Link to="/agents" className="text-xs font-medium text-indigo-300 hover:underline">
              Control Center →
            </Link>
          </div>
          {data.recent_agent_activity.length === 0 ? (
            <div className="rounded-xl border border-dashed border-slate-700/80 p-6 text-center text-xs text-slate-400">
              No autonomous agent runs recorded yet.
            </div>
          ) : (
            <ul className="space-y-3">
              {data.recent_agent_activity.map((run) => (
                <li key={run.id} className="glass-panel-subtle rounded-xl p-3.5">
                  <div className="flex items-center justify-between text-xs">
                    <span className="font-semibold text-white">{run.workflow_type}</span>
                    <span className="rounded-full bg-slate-800 px-2 py-0.5 text-[10px] text-indigo-300">
                      {run.status} · {run.total_duration_ms}ms
                    </span>
                  </div>
                  <div className="mt-1 text-[11px] text-slate-400">
                    Agents: {run.selected_agents.join(' → ') || 'Orchestrator'}
                  </div>
                </li>
              ))}
            </ul>
          )}
        </div>

        <div className="glass-panel rounded-2xl p-6">
          <div className="mb-4 flex items-center justify-between">
            <h2 className="flex items-center gap-2 text-base font-semibold text-white">
              <FileText className="h-4 w-4 text-emerald-400" aria-hidden="true" />
              Recent Content Drafts
            </h2>
            <Link to="/library" className="text-xs font-medium text-indigo-300 hover:underline">
              Content Library →
            </Link>
          </div>
          {data.recent_content.length === 0 ? (
            <div className="rounded-xl border border-dashed border-slate-700/80 p-6 text-center text-xs text-slate-400">
              No content drafts saved yet.
            </div>
          ) : (
            <ul className="space-y-3">
              {data.recent_content.map((c) => (
                <li key={c.id} className="glass-panel-subtle flex items-center justify-between gap-3 rounded-xl p-3.5">
                  <div className="min-w-0">
                    <div className="truncate text-sm font-medium text-white">{c.title}</div>
                    <div className="mt-0.5 text-xs text-slate-400">
                      {c.platform} · {c.content_type} · {c.generation_source}
                    </div>
                  </div>
                  <span className="shrink-0 rounded-full bg-slate-800 px-2.5 py-0.5 text-[10px] font-medium text-slate-200">
                    {c.status}
                  </span>
                </li>
              ))}
            </ul>
          )}
        </div>
      </section>
    </div>
  )
}

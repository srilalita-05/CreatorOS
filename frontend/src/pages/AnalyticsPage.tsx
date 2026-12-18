import { useCallback, useEffect, useState } from 'react'
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import { AlertTriangle, BarChart3, Brain, Plus, Sparkles } from 'lucide-react'
import { useToast } from '../contexts/ToastContext'
import { apiClient, extractApiError } from '../services/api'
import type { AnalyticsOverviewResponse } from '../types/api'

interface LearningResponse {
  learning_insights: {
    what_works: string[]
    needs_improvement: string[]
    possible_explanations: string[]
    suggested_experiments: string[]
    future_strategy_changes: string[]
    durable_memory_lesson: string
    data_caveat: string
  }
}

export function AnalyticsPage() {
  const { showToast } = useToast()
  const [data, setData] = useState<AnalyticsOverviewResponse | null>(null)
  const [loading, setLoading] = useState(true)
  const [learning, setLearning] = useState<LearningResponse['learning_insights'] | null>(null)
  const [runningLearn, setRunningLearn] = useState(false)
  const [allowFallback, setAllowFallback] = useState(true)

  // Log real metric form
  const [platform, setPlatform] = useState('Instagram')
  const [format, setFormat] = useState('Reel')
  const [views, setViews] = useState(1500)
  const [likes, setLikes] = useState(120)
  const [saves, setSaves] = useState(85)

  const loadAnalytics = useCallback(async () => {
    setLoading(true)
    try {
      const res = await apiClient.get<AnalyticsOverviewResponse>('/analytics/overview')
      setData(res.data)
    } catch (err) {
      showToast(extractApiError(err, 'Failed to load analytics'), 'error')
    } finally {
      setLoading(false)
    }
  }, [showToast])

  useEffect(() => {
    void loadAnalytics()
  }, [loadAnalytics])

  const handleLogMetric = async (e: React.FormEvent) => {
    e.preventDefault()
    try {
      await apiClient.post('/analytics/records', {
        platform,
        content_format: format,
        views,
        likes,
        saves,
        notes: 'Logged manually by creator',
      })
      showToast('Real analytics record saved.', 'success')
      await loadAnalytics()
    } catch (err) {
      showToast(extractApiError(err, 'Could not log metric'), 'error')
    }
  }

  const handleRunLearning = async () => {
    setRunningLearn(true)
    try {
      const res = await apiClient.post<LearningResponse>('/analytics/learn', {
        question: 'What content patterns appear to work best and what should we adjust next week?',
        allow_preview_fallback: allowFallback,
      })
      setLearning(res.data.learning_insights)
      showToast('Performance Learning Agent distilled new lessons & updated memory!', 'success')
      await loadAnalytics()
    } catch (err) {
      showToast(extractApiError(err, 'Performance learning run failed'), 'error')
    } finally {
      setRunningLearn(false)
    }
  }

  if (loading || !data) {
    return (
      <div className="glass-panel rounded-2xl p-8 text-center text-xs text-slate-400">
        Loading Growth &amp; Learning Analytics…
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-white sm:text-3xl">Growth &amp; Learning Loop</h1>
          <p className="mt-1 text-sm text-slate-400">
            Track output volume, engagement signals, feedback history, and autonomous Performance Learning insights.
          </p>
        </div>
        <div className="flex items-center gap-3">
          <label className="flex cursor-pointer items-center gap-2 text-xs text-slate-300">
            <input
              type="checkbox"
              checked={allowFallback}
              onChange={(e) => setAllowFallback(e.target.checked)}
              className="accent-indigo-500"
            />
            Offline preview fallback
          </label>
          <button
            type="button"
            onClick={handleRunLearning}
            disabled={runningLearn}
            className="inline-flex items-center gap-2 rounded-xl bg-gradient-to-r from-indigo-600 to-violet-600 px-4 py-2.5 text-xs font-semibold text-white hover:opacity-95 disabled:opacity-60"
          >
            <Sparkles className="h-4 w-4" aria-hidden="true" />
            {runningLearn ? 'Synthesizing Lessons…' : 'Run Performance Learning Agent'}
          </button>
        </div>
      </div>

      {/* Data Integrity Label */}
      <div
        className={`flex items-center gap-3 rounded-2xl border px-4 py-3 text-xs ${
          data.data_integrity.has_sample_demo_data
            ? 'border-amber-500/40 bg-amber-500/10 text-amber-100'
            : 'border-emerald-500/35 bg-emerald-500/10 text-emerald-100'
        }`}
      >
        <AlertTriangle className="h-4 w-4 shrink-0" aria-hidden="true" />
        <span>
          {data.data_integrity.data_source_label} · {data.data_integrity.real_records_count} real{' '}
          record{data.data_integrity.real_records_count === 1 ? '' : 's'} ·{' '}
          {data.data_integrity.sample_demo_records_count} sample
        </span>
      </div>

      {/* KPI Row */}
      <section className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <div className="glass-panel rounded-2xl p-5">
          <div className="text-xs text-slate-400">Content Created</div>
          <div className="mt-1 text-2xl font-bold text-white tabular-nums">
            {data.counts.content_created}
          </div>
          <div className="mt-1 text-xs text-indigo-300">{data.counts.content_approved} approved</div>
        </div>
        <div className="glass-panel rounded-2xl p-5">
          <div className="text-xs text-slate-400">Scheduled / Published</div>
          <div className="mt-1 text-2xl font-bold text-white tabular-nums">
            {data.counts.content_scheduled} / {data.counts.published_verified}
          </div>
          <div className="mt-1 text-xs text-slate-400">Internal plan vs verified external</div>
        </div>
        <div className="glass-panel rounded-2xl p-5">
          <div className="text-xs text-slate-400">Tracked Views</div>
          <div className="mt-1 text-2xl font-bold text-white tabular-nums">
            {data.engagement_totals.views.toLocaleString()}
          </div>
          <div className="mt-1 text-xs text-blue-300">
            {data.engagement_totals.likes.toLocaleString()} likes
          </div>
        </div>
        <div className="glass-panel rounded-2xl p-5">
          <div className="text-xs text-slate-400">Saves &amp; Shares</div>
          <div className="mt-1 text-2xl font-bold text-white tabular-nums">
            {(data.engagement_totals.saves + data.engagement_totals.shares).toLocaleString()}
          </div>
          <div className="mt-1 text-xs text-violet-300">
            {data.feedback_patterns.length} feedback lessons
          </div>
        </div>
      </section>

      {/* Learning Agent Output */}
      {learning && (
        <section className="glass-panel space-y-4 rounded-3xl border-indigo-500/40 p-6">
          <div className="flex items-center gap-2 text-sm font-bold text-white">
            <Brain className="h-4 w-4 text-indigo-400" aria-hidden="true" />
            Performance Learning Agent Recommendations
          </div>
          <div className="grid gap-4 md:grid-cols-2 text-xs">
            <div className="glass-panel-subtle rounded-xl p-4">
              <div className="font-semibold text-emerald-300">What Appears to Work</div>
              <ul className="mt-1.5 list-disc space-y-1 pl-4 text-slate-300">
                {learning.what_works.map((w, i) => (
                  <li key={i}>{w}</li>
                ))}
              </ul>
            </div>
            <div className="glass-panel-subtle rounded-xl p-4">
              <div className="font-semibold text-amber-300">Needs Improvement</div>
              <ul className="mt-1.5 list-disc space-y-1 pl-4 text-slate-300">
                {learning.needs_improvement.map((n, i) => (
                  <li key={i}>{n}</li>
                ))}
              </ul>
            </div>
            <div className="glass-panel-subtle rounded-xl p-4">
              <div className="font-semibold text-blue-300">Suggested Experiments</div>
              <ul className="mt-1.5 list-disc space-y-1 pl-4 text-slate-300">
                {learning.suggested_experiments.map((e, i) => (
                  <li key={i}>{e}</li>
                ))}
              </ul>
            </div>
            <div className="glass-panel-subtle rounded-xl p-4">
              <div className="font-semibold text-violet-300">Durable Lesson Retained</div>
              <p className="mt-1.5 text-slate-200">{learning.durable_memory_lesson}</p>
              <p className="mt-2 text-[11px] text-slate-400">{learning.data_caveat}</p>
            </div>
          </div>
        </section>
      )}

      {/* Charts */}
      <section className="grid gap-6 lg:grid-cols-2">
        <div className="glass-panel rounded-3xl p-6">
          <h2 className="mb-4 flex items-center gap-2 text-sm font-semibold text-white">
            <BarChart3 className="h-4 w-4 text-blue-400" aria-hidden="true" />
            Views &amp; Saves Trend {data.data_integrity.has_sample_demo_data && '(Includes Sample Demo Data)'}
          </h2>
          <div className="h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={data.performance_trends}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                <XAxis dataKey="date" stroke="#94a3b8" fontSize={11} />
                <YAxis stroke="#94a3b8" fontSize={11} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: '#0f172a',
                    borderColor: '#334155',
                    borderRadius: 12,
                    fontSize: 12,
                  }}
                />
                <Area type="monotone" dataKey="views" stroke="#6366f1" fill="#6366f1" fillOpacity={0.2} />
                <Area type="monotone" dataKey="saves" stroke="#38bdf8" fill="#38bdf8" fillOpacity={0.2} />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="glass-panel rounded-3xl p-6">
          <h2 className="mb-4 text-sm font-semibold text-white">Platform Content Distribution</h2>
          <div className="h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.platform_distribution}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                <XAxis dataKey="name" stroke="#94a3b8" fontSize={11} />
                <YAxis stroke="#94a3b8" fontSize={11} allowDecimals={false} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: '#0f172a',
                    borderColor: '#334155',
                    borderRadius: 12,
                    fontSize: 12,
                  }}
                />
                <Bar dataKey="count" fill="#8b5cf6" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </section>

      {/* Log Real Metric + Learning History */}
      <section className="grid gap-6 lg:grid-cols-2">
        <form onSubmit={handleLogMetric} className="glass-panel space-y-3 rounded-2xl p-6">
          <h2 className="text-sm font-semibold text-white">Log Real Post Performance (Non-Demo)</h2>
          <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 text-xs">
            <div>
              <label className="block text-slate-400">Platform</label>
              <select
                value={platform}
                onChange={(e) => setPlatform(e.target.value)}
                className="mt-1 w-full rounded-lg border border-slate-700 bg-slate-950 px-2.5 py-2 text-white"
              >
                <option>Instagram</option>
                <option>YouTube</option>
                <option>LinkedIn</option>
                <option>X</option>
              </select>
            </div>
            <div>
              <label className="block text-slate-400">Format</label>
              <input
                type="text"
                value={format}
                onChange={(e) => setFormat(e.target.value)}
                className="mt-1 w-full rounded-lg border border-slate-700 bg-slate-950 px-2.5 py-2 text-white"
              />
            </div>
            <div>
              <label className="block text-slate-400">Views</label>
              <input
                type="number"
                value={views}
                onChange={(e) => setViews(Number(e.target.value))}
                className="mt-1 w-full rounded-lg border border-slate-700 bg-slate-950 px-2.5 py-2 text-white"
              />
            </div>
            <div>
              <label className="block text-slate-400">Likes</label>
              <input
                type="number"
                value={likes}
                onChange={(e) => setLikes(Number(e.target.value))}
                className="mt-1 w-full rounded-lg border border-slate-700 bg-slate-950 px-2.5 py-2 text-white"
              />
            </div>
            <div>
              <label className="block text-slate-400">Saves</label>
              <input
                type="number"
                value={saves}
                onChange={(e) => setSaves(Number(e.target.value))}
                className="mt-1 w-full rounded-lg border border-slate-700 bg-slate-950 px-2.5 py-2 text-white"
              />
            </div>
          </div>
          <button
            type="submit"
            className="inline-flex items-center gap-1.5 rounded-xl bg-indigo-600 px-4 py-2 text-xs font-semibold text-white hover:bg-indigo-500"
          >
            <Plus className="h-3.5 w-3.5" aria-hidden="true" />
            Save Real Metric
          </button>
        </form>

        <div className="glass-panel rounded-2xl p-6">
          <h2 className="mb-3 text-sm font-semibold text-white">
            Creator Learning History ({data.feedback_patterns.length})
          </h2>
          {data.feedback_patterns.length === 0 ? (
            <p className="text-xs text-slate-400">
              Submit ratings and feedback in AI Content Studio to build your visible learning history.
            </p>
          ) : (
            <ul className="max-h-60 space-y-2 overflow-y-auto pr-1 text-xs">
              {data.feedback_patterns.map((f) => (
                <li key={f.id} className="glass-panel-subtle rounded-xl p-3">
                  <div className="flex items-center justify-between">
                    <span className="font-semibold text-indigo-300">
                      Rating {f.rating}/5 · {f.verdict}
                    </span>
                    <span className="text-[10px] text-slate-400">
                      {f.retained_in_memory ? 'Hindsight Synced' : 'Local Feedback'}
                    </span>
                  </div>
                  <p className="mt-1 text-slate-200">{f.lesson}</p>
                </li>
              ))}
            </ul>
          )}
        </div>
      </section>
    </div>
  )
}

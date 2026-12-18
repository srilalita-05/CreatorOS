import { useCallback, useEffect, useState } from 'react'
import {
  AlertTriangle,
  ArrowRight,
  Brain,
  CheckCircle2,
  Database,
  Plus,
  RefreshCw,
  Search,
  Sparkles,
  Trash2,
} from 'lucide-react'
import { useToast } from '../contexts/ToastContext'
import { apiClient, extractApiError } from '../services/api'
import type { BeforeAfterDemoResponse, MemoryInspectResponse } from '../types/api'

export function MemoryPage() {
  const { showToast } = useToast()

  const [inspectData, setInspectData] = useState<MemoryInspectResponse | null>(null)
  const [loading, setLoading] = useState(true)

  // Before / After Demo State
  const [demoPrompt, setDemoPrompt] = useState(
    'Create an Instagram Reel idea about using AI tools effectively'
  )
  const [demoFeedback, setDemoFeedback] = useState(
    'I prefer Telugu-English explanations. Avoid overly technical introductions. Give practical examples for college students.'
  )
  const [allowFallback, setAllowFallback] = useState(true)
  const [runningDemo, setRunningDemo] = useState(false)
  const [demoResult, setDemoResult] = useState<BeforeAfterDemoResponse | null>(null)

  // Retain / Recall / Reflect controls
  const [newMemory, setNewMemory] = useState('')
  const [recallQuery, setRecallQuery] = useState('')
  const [recallOutput, setRecallOutput] = useState<string[]>([])
  const [reflectQuery, setReflectQuery] = useState(
    'What content style and topics does this creator consistently prefer vs reject?'
  )
  const [reflectOutput, setReflectOutput] = useState<string | null>(null)
  const [busyAction, setBusyAction] = useState(false)

  const loadMemories = useCallback(async () => {
    setLoading(true)
    try {
      const res = await apiClient.get<MemoryInspectResponse>('/memory/inspect')
      setInspectData(res.data)
    } catch (err) {
      showToast(extractApiError(err, 'Failed to inspect memory bank'), 'error')
    } finally {
      setLoading(false)
    }
  }, [showToast])

  useEffect(() => {
    void loadMemories()
  }, [loadMemories])

  const handleRunBeforeAfter = async (e: React.FormEvent) => {
    e.preventDefault()
    setRunningDemo(true)
    try {
      const res = await apiClient.post<BeforeAfterDemoResponse>('/memory/before-after-demo', {
        topic_prompt: demoPrompt,
        feedback_text: demoFeedback,
        allow_preview_fallback: allowFallback,
      })
      setDemoResult(res.data)
      showToast('Before & After memory adaptation cycle completed!', 'success')
      await loadMemories()
    } catch (err) {
      showToast(extractApiError(err, 'Before/After demo failed'), 'error')
    } finally {
      setRunningDemo(false)
    }
  }

  const handleRetain = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!newMemory.trim()) return
    setBusyAction(true)
    try {
      const res = await apiClient.post<{ hindsight_synced: boolean; status: string; error_message: string }>(
        '/memory/retain',
        { content: newMemory.trim(), context: 'manual_creator_memory' }
      )
      showToast(
        res.data.hindsight_synced
          ? 'Memory retained in Hindsight!'
          : `Saved to audit trail (Hindsight ${res.data.status}: ${res.data.error_message})`,
        res.data.hindsight_synced ? 'success' : 'info'
      )
      setNewMemory('')
      await loadMemories()
    } catch (err) {
      showToast(extractApiError(err, 'Retain failed'), 'error')
    } finally {
      setBusyAction(false)
    }
  }

  const handleRecall = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!recallQuery.trim()) return
    setBusyAction(true)
    try {
      const res = await apiClient.post<{
        hindsight_memories: Array<{ text: string }>
        relational_fallback_facts: Array<{ text: string }>
        memory_used_summary: string
      }>('/memory/recall', { query: recallQuery.trim() })
      const items =
        res.data.hindsight_memories.length > 0
          ? res.data.hindsight_memories.map((m) => `[Hindsight] ${m.text}`)
          : res.data.relational_fallback_facts.map((m) => `[Local DB Fallback] ${m.text}`)
      setRecallOutput(items.length > 0 ? items : [res.data.memory_used_summary])
    } catch (err) {
      showToast(extractApiError(err, 'Recall failed'), 'error')
    } finally {
      setBusyAction(false)
    }
  }

  const handleReflect = async () => {
    if (!reflectQuery.trim()) return
    setBusyAction(true)
    try {
      const res = await apiClient.post<{
        hindsight_synced: boolean
        synthesis_text: string
        error_message: string
      }>('/memory/reflect', { query: reflectQuery.trim() })
      setReflectOutput(
        res.data.hindsight_synced
          ? res.data.synthesis_text
          : `Hindsight unavailable: ${res.data.error_message}`
      )
    } catch (err) {
      showToast(extractApiError(err, 'Reflect failed'), 'error')
    } finally {
      setBusyAction(false)
    }
  }

  const handleInvalidateMemory = async (memoryId: string) => {
    try {
      await apiClient.patch(`/memory/${memoryId}`, {
        invalidate: true,
        reason: 'Invalidated by creator in Memory Inspector',
      })
      showToast('Memory marked invalidated in Hindsight.', 'info')
      await loadMemories()
    } catch (err) {
      showToast(extractApiError(err, 'Failed to invalidate memory'), 'error')
    }
  }

  const handleClearBank = async () => {
    try {
      const res = await apiClient.delete<{ message: string }>('/memory/bank')
      showToast(res.data.message, 'info')
      await loadMemories()
    } catch (err) {
      showToast(extractApiError(err, 'Failed to clear bank'), 'error')
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-white sm:text-3xl">
            Hindsight Memory &amp; Learning Proof
          </h1>
          <p className="mt-1 text-sm text-slate-400">
            Inspect isolated per-creator memory banks, test Retain / Recall / Reflect, and run the Before &amp; After adaptation proof.
          </p>
        </div>

        <button
          type="button"
          onClick={() => void loadMemories()}
          className="inline-flex items-center gap-2 rounded-xl border border-slate-700 bg-slate-900/70 px-3.5 py-2 text-xs font-semibold text-slate-200 hover:bg-slate-800"
        >
          <RefreshCw className="h-3.5 w-3.5" aria-hidden="true" />
          Refresh Status
        </button>
      </div>

      {/* Connection Banner */}
      {inspectData && (
        <div
          className={`flex flex-wrap items-center justify-between gap-4 rounded-2xl border p-4 text-xs ${
            inspectData.hindsight_connected
              ? 'border-emerald-500/35 bg-emerald-500/10 text-emerald-100'
              : 'border-amber-500/35 bg-amber-500/10 text-amber-100'
          }`}
        >
          <div className="flex items-center gap-3">
            {inspectData.hindsight_connected ? (
              <CheckCircle2 className="h-5 w-5 shrink-0 text-emerald-400" aria-hidden="true" />
            ) : (
              <AlertTriangle className="h-5 w-5 shrink-0 text-amber-400" aria-hidden="true" />
            )}
            <div>
              <div className="font-semibold">
                Isolated Bank: <span className="font-mono">{inspectData.bank_id}</span> ·{' '}
                {inspectData.hindsight_connected
                  ? 'Hindsight Live Connected'
                  : 'Hindsight Server Offline (Audit Trail & Relational Preferences Active)'}
              </div>
              {inspectData.error_message && (
                <div className="mt-0.5 opacity-80">{inspectData.error_message}</div>
              )}
            </div>
          </div>

          <button
            type="button"
            onClick={handleClearBank}
            className="inline-flex items-center gap-1.5 rounded-xl border border-rose-500/35 bg-rose-500/15 px-3 py-1.5 text-xs font-semibold text-rose-200 hover:bg-rose-500/25"
          >
            <Trash2 className="h-3.5 w-3.5" aria-hidden="true" />
            Clear Bank
          </button>
        </div>
      )}

      {/* Central Hackathon Demo: Before & After Memory Learning */}
      <section className="glass-panel space-y-5 rounded-3xl p-6">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div>
            <div className="inline-flex items-center gap-1.5 text-xs font-semibold text-indigo-300">
              <Sparkles className="h-3.5 w-3.5" aria-hidden="true" />
              Core Hackathon Demonstration
            </div>
            <h2 className="mt-1 text-lg font-bold text-white">
              Before vs. After: Cross-Session Memory Adaptation
            </h2>
          </div>
          <label className="flex cursor-pointer items-center gap-2 text-xs text-slate-300">
            <input
              type="checkbox"
              checked={allowFallback}
              onChange={(e) => setAllowFallback(e.target.checked)}
              className="accent-indigo-500"
            />
            Allow offline preview if GEMINI_API_KEY unset
          </label>
        </div>

        <form onSubmit={handleRunBeforeAfter} className="grid gap-4 lg:grid-cols-2">
          <div>
            <label htmlFor="demo-prompt" className="mb-1 block text-xs font-medium text-slate-300">
              Session 1 &amp; Session 2 Creator Request
            </label>
            <input
              id="demo-prompt"
              type="text"
              value={demoPrompt}
              onChange={(e) => setDemoPrompt(e.target.value)}
              className="w-full rounded-xl border border-slate-700 bg-slate-950/75 px-3.5 py-2 text-sm text-white"
            />
          </div>
          <div>
            <label htmlFor="demo-fb" className="mb-1 block text-xs font-medium text-slate-300">
              Creator Feedback Stored Between Sessions
            </label>
            <input
              id="demo-fb"
              type="text"
              value={demoFeedback}
              onChange={(e) => setDemoFeedback(e.target.value)}
              className="w-full rounded-xl border border-slate-700 bg-slate-950/75 px-3.5 py-2 text-sm text-white"
            />
          </div>
          <div className="lg:col-span-2">
            <button
              type="submit"
              disabled={runningDemo}
              className="inline-flex items-center gap-2 rounded-xl bg-gradient-to-r from-indigo-600 to-violet-600 px-5 py-2.5 text-xs font-semibold text-white shadow-lg shadow-indigo-600/25 hover:opacity-95 disabled:opacity-60"
            >
              <Brain className="h-4 w-4" aria-hidden="true" />
              {runningDemo ? 'Running Session 1 → Retain → Session 2…' : 'Run Live Before & After Proof'}
            </button>
          </div>
        </form>

        {demoResult && (
          <div className="space-y-4 border-t border-slate-800 pt-5">
            <div className="grid gap-4 lg:grid-cols-2">
              <div className="glass-panel-subtle space-y-2 rounded-2xl border-slate-700/80 p-5">
                <div className="flex items-center justify-between text-xs">
                  <span className="font-semibold text-slate-400">SESSION 1 · STATELESS BASELINE</span>
                  <span className="rounded bg-slate-800 px-2 py-0.5 text-[10px] text-slate-300">
                    {demoResult.session_1_baseline.generation_source}
                  </span>
                </div>
                <div className="text-base font-bold text-white">
                  {demoResult.session_1_baseline.title}
                </div>
                <p className="text-xs italic text-slate-300">
                  &ldquo;{demoResult.session_1_baseline.hook}&rdquo;
                </p>
                <div className="text-xs text-slate-400">
                  Style: {demoResult.session_1_baseline.language_style}
                </div>
                <ul className="list-disc space-y-1 pl-4 text-xs text-slate-400">
                  {demoResult.session_1_baseline.outline.map((pt, i) => (
                    <li key={i}>{pt}</li>
                  ))}
                </ul>
              </div>

              <div className="glass-panel-subtle space-y-2 rounded-2xl border-indigo-500/45 bg-indigo-950/25 p-5">
                <div className="flex items-center justify-between text-xs">
                  <span className="font-semibold text-indigo-300">SESSION 2 · MEMORY-ADAPTED</span>
                  <span className="rounded bg-indigo-500/20 px-2 py-0.5 text-[10px] text-indigo-200">
                    {demoResult.session_2_adapted.generation_source}
                  </span>
                </div>
                <div className="text-base font-bold text-white">
                  {demoResult.session_2_adapted.title}
                </div>
                <p className="text-xs italic text-indigo-100">
                  &ldquo;{demoResult.session_2_adapted.hook}&rdquo;
                </p>
                <div className="text-xs text-indigo-300">
                  Style: {demoResult.session_2_adapted.language_style}
                </div>
                <ul className="list-disc space-y-1 pl-4 text-xs text-slate-200">
                  {demoResult.session_2_adapted.outline.map((pt, i) => (
                    <li key={i}>{pt}</li>
                  ))}
                </ul>
              </div>
            </div>

            <div className="rounded-2xl border border-indigo-500/30 bg-slate-900/80 p-4 text-xs space-y-1.5">
              <div className="font-semibold text-white flex items-center gap-2">
                <ArrowRight className="h-4 w-4 text-indigo-400" aria-hidden="true" />
                What Changed &amp; Why
              </div>
              <p className="text-slate-300">{demoResult.what_changed_and_why}</p>
              <p className="text-indigo-300">Retrieved Memory: {demoResult.memory_used_summary}</p>
              <p className="text-slate-400">{demoResult.hindsight_status_note}</p>
            </div>
          </div>
        )}
      </section>

      {/* Direct Retain / Recall / Reflect Tools */}
      <section className="grid gap-6 lg:grid-cols-3">
        <form onSubmit={handleRetain} className="glass-panel space-y-3 rounded-2xl p-5">
          <h3 className="flex items-center gap-2 text-sm font-semibold text-white">
            <Plus className="h-4 w-4 text-indigo-400" aria-hidden="true" />
            Retain New Preference
          </h3>
          <textarea
            rows={3}
            value={newMemory}
            onChange={(e) => setNewMemory(e.target.value)}
            placeholder="e.g. Always keep Reel hooks under 4 seconds with a direct student example."
            className="w-full rounded-xl border border-slate-700 bg-slate-950/75 px-3 py-2 text-xs text-white"
          />
          <button
            type="submit"
            disabled={busyAction}
            className="w-full rounded-xl bg-indigo-600 py-2 text-xs font-semibold text-white hover:bg-indigo-500"
          >
            Retain to Hindsight
          </button>
        </form>

        <form onSubmit={handleRecall} className="glass-panel space-y-3 rounded-2xl p-5">
          <h3 className="flex items-center gap-2 text-sm font-semibold text-white">
            <Search className="h-4 w-4 text-blue-400" aria-hidden="true" />
            Recall Memories
          </h3>
          <input
            type="text"
            value={recallQuery}
            onChange={(e) => setRecallQuery(e.target.value)}
            placeholder="e.g. What language and tone does creator prefer?"
            className="w-full rounded-xl border border-slate-700 bg-slate-950/75 px-3 py-2 text-xs text-white"
          />
          <button
            type="submit"
            disabled={busyAction}
            className="w-full rounded-xl bg-blue-600 py-2 text-xs font-semibold text-white hover:bg-blue-500"
          >
            Query Recall
          </button>
          {recallOutput.length > 0 && (
            <ul className="space-y-1.5 text-[11px] text-slate-300">
              {recallOutput.map((line, idx) => (
                <li key={idx} className="rounded-lg bg-slate-900/70 p-2">
                  {line}
                </li>
              ))}
            </ul>
          )}
        </form>

        <div className="glass-panel space-y-3 rounded-2xl p-5">
          <h3 className="flex items-center gap-2 text-sm font-semibold text-white">
            <Brain className="h-4 w-4 text-violet-400" aria-hidden="true" />
            Reflect Synthesis
          </h3>
          <textarea
            rows={2}
            value={reflectQuery}
            onChange={(e) => setReflectQuery(e.target.value)}
            className="w-full rounded-xl border border-slate-700 bg-slate-950/75 px-3 py-2 text-xs text-white"
          />
          <button
            type="button"
            onClick={handleReflect}
            disabled={busyAction}
            className="w-full rounded-xl bg-violet-600 py-2 text-xs font-semibold text-white hover:bg-violet-500"
          >
            Run Hindsight Reflect
          </button>
          {reflectOutput && (
            <div className="rounded-xl bg-slate-900/80 p-3 text-xs text-slate-200">
              {reflectOutput}
            </div>
          )}
        </div>
      </section>

      {/* Live Hindsight Memories + Audit Trail */}
      <section className="grid gap-6 lg:grid-cols-2">
        <div className="glass-panel rounded-2xl p-6">
          <h2 className="mb-3 flex items-center gap-2 text-base font-semibold text-white">
            <Database className="h-4 w-4 text-indigo-400" aria-hidden="true" />
            Live Hindsight Bank Records ({inspectData?.hindsight_memories.length || 0})
          </h2>
          {loading ? (
            <p className="text-xs text-slate-400">Loading…</p>
          ) : !inspectData || inspectData.hindsight_memories.length === 0 ? (
            <p className="text-xs text-slate-400">
              No live Hindsight records returned (either bank is empty or Hindsight server is offline).
            </p>
          ) : (
            <ul className="space-y-2.5">
              {inspectData.hindsight_memories.map((m) => (
                <li key={m.id} className="glass-panel-subtle flex items-start justify-between gap-3 rounded-xl p-3 text-xs">
                  <div className="space-y-1">
                    <span
                      className={`inline-block rounded-full px-2 py-0.5 text-[10px] font-medium ${
                        m.classification === 'ai_inference'
                          ? 'bg-violet-500/20 text-violet-200'
                          : 'bg-emerald-500/20 text-emerald-200'
                      }`}
                    >
                      {m.classification === 'ai_inference' ? 'AI Inference (Observation)' : 'Stored Fact'}
                    </span>
                    <p className="text-slate-200">{m.text}</p>
                  </div>
                  <button
                    type="button"
                    onClick={() => handleInvalidateMemory(m.id)}
                    className="shrink-0 rounded-lg border border-slate-700 px-2 py-1 text-[10px] text-slate-300 hover:border-rose-500/40 hover:text-rose-200"
                  >
                    Invalidate
                  </button>
                </li>
              ))}
            </ul>
          )}
        </div>

        <div className="glass-panel rounded-2xl p-6">
          <h2 className="mb-3 text-base font-semibold text-white">
            Memory Operations Audit Trail ({inspectData?.audit_events.length || 0})
          </h2>
          <div className="max-h-96 space-y-2.5 overflow-y-auto pr-1">
            {inspectData?.audit_events.map((ev) => (
              <div key={ev.id} className="glass-panel-subtle rounded-xl p-3 text-xs">
                <div className="flex items-center justify-between gap-2">
                  <span className="font-semibold uppercase text-indigo-300">
                    {ev.operation} · {ev.memory_kind}
                  </span>
                  <span
                    className={`rounded-full px-2 py-0.5 text-[10px] ${
                      ev.hindsight_synced
                        ? 'bg-emerald-500/20 text-emerald-200'
                        : 'bg-amber-500/20 text-amber-200'
                    }`}
                  >
                    {ev.hindsight_synced ? 'Hindsight Synced' : ev.status}
                  </span>
                </div>
                <p className="mt-1 text-slate-300">{ev.summary}</p>
              </div>
            ))}
          </div>
        </div>
      </section>
    </div>
  )
}

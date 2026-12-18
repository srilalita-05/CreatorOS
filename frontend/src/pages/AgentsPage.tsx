import { useCallback, useEffect, useState } from 'react'
import { Bot, Play, RefreshCw } from 'lucide-react'
import { AgentPipelineGraph } from '../components/AgentPipelineGraph'
import { useToast } from '../contexts/ToastContext'
import { apiClient, extractApiError } from '../services/api'
import type { AgentRunItem } from '../types/api'

interface AgentCatalogItem {
  name: string
  role: string
}

export function AgentsPage() {
  const { showToast } = useToast()
  const [catalog, setCatalog] = useState<AgentCatalogItem[]>([])
  const [workflows, setWorkflows] = useState<Record<string, string[]>>({})
  const [runs, setRuns] = useState<AgentRunItem[]>([])
  const [selectedRun, setSelectedRun] = useState<AgentRunItem | null>(null)
  const [loading, setLoading] = useState(true)

  const [workflowType, setWorkflowType] = useState('full_autonomous_pipeline')
  const [requestText, setRequestText] = useState(
    'Design an engaging Telugu-English Reel and LinkedIn breakdown on practical AI study workflows'
  )
  const [allowFallback, setAllowFallback] = useState(false)
  const [running, setRunning] = useState(false)

  const loadData = useCallback(async () => {
    setLoading(true)
    try {
      const [catRes, runsRes] = await Promise.all([
        apiClient.get<{ agents: AgentCatalogItem[]; workflows: Record<string, string[]> }>('/agents/catalog'),
        apiClient.get<AgentRunItem[]>('/agents/runs'),
      ])
      setCatalog(catRes.data.agents)
      setWorkflows(catRes.data.workflows)
      setRuns(runsRes.data)
      if (runsRes.data.length > 0) {
        setSelectedRun((prev) =>
          prev ? runsRes.data.find((r) => r.id === prev.id) || runsRes.data[0] : runsRes.data[0]
        )
      }
    } catch (err) {
      showToast(extractApiError(err, 'Failed to load Agent Control Center'), 'error')
    } finally {
      setLoading(false)
    }
  }, [showToast])

  useEffect(() => {
    void loadData()
  }, [loadData])

  const handleTrigger = async (e: React.FormEvent) => {
    e.preventDefault()
    setRunning(true)
    try {
      const res = await apiClient.post<AgentRunItem>('/agents/orchestrate', {
        workflow_type: workflowType,
        request_text: requestText,
        target_platforms: ['Instagram', 'YouTube', 'LinkedIn', 'X'],
        allow_preview_fallback: allowFallback,
      })
      setRuns((prev) => [res.data, ...prev])
      setSelectedRun(res.data)
      showToast(`Orchestration Run #${res.data.id} finished (${res.data.status})`, 'success')
    } catch (err) {
      showToast(extractApiError(err, 'Orchestration failed'), 'error')
      await loadData()
    } finally {
      setRunning(false)
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-white sm:text-3xl">Agent Control Center</h1>
          <p className="mt-1 text-sm text-slate-400">
            Inspect live multi-agent orchestration runs, structured JSON handoffs, memory operations, and execution latencies.
          </p>
        </div>
        <button
          type="button"
          onClick={() => void loadData()}
          className="inline-flex items-center gap-2 rounded-xl border border-slate-700 bg-slate-900/70 px-3.5 py-2 text-xs font-semibold text-slate-200 hover:bg-slate-800"
        >
          <RefreshCw className="h-3.5 w-3.5" aria-hidden="true" />
          Refresh Traces
        </button>
      </div>

      {/* Trigger Custom Workflow */}
      <form onSubmit={handleTrigger} className="glass-panel space-y-4 rounded-3xl p-6">
        <div className="grid gap-4 lg:grid-cols-3">
          <div>
            <label htmlFor="wf-select" className="mb-1 block text-xs font-medium text-slate-300">
              Workflow Pipeline
            </label>
            <select
              id="wf-select"
              value={workflowType}
              onChange={(e) => setWorkflowType(e.target.value)}
              className="w-full rounded-xl border border-slate-700 bg-slate-950/75 px-3 py-2.5 text-sm text-white"
            >
              {Object.keys(workflows)
                .filter((w) => w !== 'video_repurposing')
                .map((wf) => (
                  <option key={wf} value={wf}>
                    {wf} ({workflows[wf].length} agents)
                  </option>
                ))}
            </select>
          </div>
          <div className="lg:col-span-2">
            <label htmlFor="wf-prompt" className="mb-1 block text-xs font-medium text-slate-300">
              Orchestrator Prompt
            </label>
            <input
              id="wf-prompt"
              type="text"
              required
              value={requestText}
              onChange={(e) => setRequestText(e.target.value)}
              className="w-full rounded-xl border border-slate-700 bg-slate-950/75 px-3.5 py-2.5 text-sm text-white"
            />
          </div>
        </div>

        <div className="flex flex-wrap items-center justify-between gap-4">
          <label className="flex cursor-pointer items-center gap-2 text-xs text-slate-300">
            <input
              type="checkbox"
              checked={allowFallback}
              onChange={(e) => setAllowFallback(e.target.checked)}
              className="accent-indigo-500"
            />
            Allow offline structural preview if GEMINI_API_KEY is unset
          </label>
          <button
            type="submit"
            disabled={running}
            className="inline-flex items-center gap-2 rounded-xl bg-gradient-to-r from-indigo-600 to-violet-600 px-5 py-2.5 text-xs font-semibold text-white hover:opacity-95 disabled:opacity-60"
          >
            <Play className="h-3.5 w-3.5" aria-hidden="true" />
            {running ? 'Running Orchestrator…' : 'Execute Autonomous Workflow'}
          </button>
        </div>
      </form>

      {/* Active Run Trace */}
      {selectedRun && (
        <div className="space-y-4">
          <AgentPipelineGraph run={selectedRun} />

          <div className="glass-panel rounded-3xl p-6">
            <h2 className="mb-4 text-base font-semibold text-white">
              Structured Agent Handoffs — Run #{selectedRun.id}
            </h2>
            <div className="space-y-3">
              {(selectedRun.messages || []).map((msg) => (
                <details
                  key={msg.id}
                  className="glass-panel-subtle rounded-2xl p-4"
                  open={msg.step_order === 1 || msg.status === 'failed'}
                >
                  <summary className="flex cursor-pointer flex-wrap items-center justify-between gap-2 text-xs font-semibold text-white">
                    <span>
                      Step {msg.step_order}: {msg.agent_name} ·{' '}
                      <span className="font-mono text-indigo-300">{msg.task_id}</span>
                    </span>
                    <span className="text-slate-400 tabular-nums">
                      {msg.status} · {msg.duration_ms}ms · {msg.tokens_used} tokens
                    </span>
                  </summary>
                  <div className="mt-3 space-y-2 border-t border-slate-800 pt-3 text-xs">
                    <div className="text-slate-400">
                      <strong className="text-slate-200">Input:</strong> {msg.input_summary}
                    </div>
                    <div className="text-slate-400">
                      <strong className="text-slate-200">Output:</strong> {msg.output_summary}
                    </div>
                    {msg.next_recommended_action && (
                      <div className="text-indigo-300">
                        <strong>Next Recommended Action:</strong> {msg.next_recommended_action}
                      </div>
                    )}
                    {msg.validation_warnings.length > 0 && (
                      <div className="rounded-lg border border-amber-500/35 bg-amber-500/10 p-2 text-amber-200">
                        Warnings: {msg.validation_warnings.join('; ')}
                      </div>
                    )}
                    <pre className="max-h-64 overflow-auto rounded-xl bg-slate-950/90 p-3 font-mono text-[11px] text-slate-300">
                      {JSON.stringify(msg.structured_output, null, 2)}
                    </pre>
                  </div>
                </details>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* Run History + Catalog */}
      <section className="grid gap-6 lg:grid-cols-2">
        <div className="glass-panel rounded-2xl p-6">
          <h2 className="mb-3 text-base font-semibold text-white">Recent Runs ({runs.length})</h2>
          {loading ? (
            <p className="text-xs text-slate-400">Loading runs…</p>
          ) : runs.length === 0 ? (
            <p className="text-xs text-slate-400">No runs executed yet.</p>
          ) : (
            <div className="space-y-2">
              {runs.map((r) => (
                <button
                  key={r.id}
                  type="button"
                  onClick={() => setSelectedRun(r)}
                  className={`w-full rounded-xl border p-3 text-left text-xs transition-colors ${
                    selectedRun?.id === r.id
                      ? 'border-indigo-500/60 bg-indigo-500/15 text-white'
                      : 'border-slate-800 bg-slate-900/50 text-slate-300 hover:bg-slate-800/60'
                  }`}
                >
                  <div className="flex items-center justify-between font-semibold">
                    <span>
                      #{r.id} · {r.workflow_type}
                    </span>
                    <span className="tabular-nums">
                      {r.status} · {r.total_duration_ms}ms
                    </span>
                  </div>
                  <div className="mt-1 truncate text-[11px] text-slate-400">{r.request_text}</div>
                </button>
              ))}
            </div>
          )}
        </div>

        <div className="glass-panel rounded-2xl p-6">
          <h2 className="mb-3 flex items-center gap-2 text-base font-semibold text-white">
            <Bot className="h-4 w-4 text-indigo-400" aria-hidden="true" />
            Specialized Agent Roster ({catalog.length})
          </h2>
          <div className="grid gap-2.5 sm:grid-cols-2">
            {catalog.map((ag) => (
              <div key={ag.name} className="glass-panel-subtle rounded-xl p-3 text-xs">
                <div className="font-semibold text-indigo-200">{ag.name}</div>
                <p className="mt-1 text-[11px] leading-snug text-slate-400">{ag.role}</p>
              </div>
            ))}
          </div>
        </div>
      </section>
    </div>
  )
}

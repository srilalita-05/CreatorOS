import { AlertTriangle, ArrowRight, Brain, CheckCircle2, Clock, Loader2, XCircle } from 'lucide-react'
import type { AgentRunItem } from '../types/api'

function StatusIcon({ status }: { status: string }) {
  if (status === 'completed') {
    return <CheckCircle2 className="h-4 w-4 text-emerald-400" aria-hidden="true" />
  }
  if (status === 'failed') {
    return <XCircle className="h-4 w-4 text-rose-400" aria-hidden="true" />
  }
  if (status === 'needs_review') {
    return <AlertTriangle className="h-4 w-4 text-amber-400" aria-hidden="true" />
  }
  if (status === 'running') {
    return <Loader2 className="h-4 w-4 animate-spin text-blue-400" aria-hidden="true" />
  }
  return <Clock className="h-4 w-4 text-slate-400" aria-hidden="true" />
}

export function AgentPipelineGraph({ run }: { run: AgentRunItem }) {
  const recallOp = run.memory_operations.find((op) => op.operation === 'recall')
  const retainOp = run.memory_operations.find((op) => op.operation === 'retain')
  const messages = run.messages || []

  return (
    <div className="glass-panel-subtle space-y-4 rounded-2xl p-4 sm:p-5">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <div className="text-xs font-semibold uppercase tracking-wider text-indigo-300">
            Execution Trace · Run #{run.id} ({run.workflow_type})
          </div>
          <p className="mt-0.5 text-xs text-slate-400">{run.output_summary}</p>
        </div>
        <div className="flex items-center gap-2 text-xs">
          <StatusIcon status={run.status} />
          <span className="font-semibold capitalize text-white">{run.status.replace('_', ' ')}</span>
          <span className="rounded-md bg-slate-800 px-2 py-0.5 font-mono text-[11px] text-slate-300 tabular-nums">
            {run.total_duration_ms}ms
          </span>
        </div>
      </div>

      {/* Visual Horizontal Workflow Sequence */}
      <div className="flex flex-wrap items-center gap-2">
        <div className="rounded-xl border border-slate-700 bg-slate-900/80 px-3 py-2 text-xs font-medium text-slate-200">
          Creator Request
        </div>
        <ArrowRight className="h-3.5 w-3.5 shrink-0 text-slate-500" aria-hidden="true" />

        <div className="rounded-xl border border-indigo-500/40 bg-indigo-500/15 px-3 py-2 text-xs">
          <div className="flex items-center gap-1.5 font-semibold text-indigo-200">
            <Brain className="h-3.5 w-3.5" aria-hidden="true" />
            Hindsight Recall
          </div>
          <div className="text-[10px] text-indigo-300/80">
            {recallOp?.hindsight_connected ? 'Live Hindsight' : 'Local DB Fallback'}
          </div>
        </div>

        {messages.map((msg) => (
          <div key={msg.id} className="flex items-center gap-2">
            <ArrowRight className="h-3.5 w-3.5 shrink-0 text-slate-500" aria-hidden="true" />
            <div
              className={`rounded-xl border px-3 py-2 text-xs ${
                msg.status === 'completed'
                  ? 'border-emerald-500/35 bg-emerald-500/10 text-emerald-100'
                  : msg.status === 'failed'
                    ? 'border-rose-500/40 bg-rose-500/15 text-rose-100'
                    : 'border-amber-500/35 bg-amber-500/10 text-amber-100'
              }`}
            >
              <div className="flex items-center gap-1.5 font-semibold">
                <StatusIcon status={msg.status} />
                <span>{msg.agent_name.replace('Agent', '')}</span>
              </div>
              <div className="mt-0.5 flex items-center gap-2 text-[10px] opacity-80 tabular-nums">
                <span>{msg.duration_ms}ms</span>
                {msg.tokens_used > 0 && <span>· {msg.tokens_used} tok</span>}
              </div>
            </div>
          </div>
        ))}

        {retainOp && (
          <>
            <ArrowRight className="h-3.5 w-3.5 shrink-0 text-slate-500" aria-hidden="true" />
            <div className="rounded-xl border border-violet-500/40 bg-violet-500/15 px-3 py-2 text-xs">
              <div className="flex items-center gap-1.5 font-semibold text-violet-200">
                <Brain className="h-3.5 w-3.5" aria-hidden="true" />
                Hindsight Retain
              </div>
              <div className="text-[10px] text-violet-300/80">
                {retainOp.hindsight_synced ? 'Synced' : 'Logged Locally'}
              </div>
            </div>
          </>
        )}
      </div>

      {run.error_message && (
        <div className="rounded-xl border border-rose-500/40 bg-rose-500/10 px-3 py-2 text-xs text-rose-200">
          Error: {run.error_message}
        </div>
      )}
    </div>
  )
}

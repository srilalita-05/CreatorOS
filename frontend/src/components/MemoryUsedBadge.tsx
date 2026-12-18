import { Brain, Info } from 'lucide-react'

interface Props {
  summary: string
  generationSource?: string
  contributingAgents?: string[]
}

function sourceLabel(source: string): string {
  if (source === 'offline_structural_preview') return 'Offline preview'
  if (source.includes('gemini')) return 'Gemini AI'
  if (source.includes('groq')) return 'Groq AI'
  if (source.includes('demo') || source.includes('sample')) return 'Sample data'
  return 'AI generated'
}

export function MemoryUsedBadge({ summary, generationSource, contributingAgents }: Props) {
  return (
    <div className="rounded-xl border border-indigo-500/30 bg-indigo-950/35 px-3.5 py-2.5 text-xs">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-2 font-semibold text-indigo-200">
          <Brain className="h-4 w-4 shrink-0 text-indigo-400" aria-hidden="true" />
          <span>How memory shaped this</span>
        </div>
        <div className="flex flex-wrap items-center gap-1.5">
          {generationSource && (
            <span
              className={`rounded-full px-2 py-0.5 text-[10px] font-medium ${
                generationSource === 'offline_structural_preview'
                  ? 'border border-amber-500/40 bg-amber-500/15 text-amber-200'
                  : 'border border-blue-500/30 bg-blue-500/15 text-blue-200'
              }`}
            >
              {sourceLabel(generationSource)}
            </span>
          )}
        </div>
      </div>
      <p className="mt-1.5 flex items-start gap-1.5 text-slate-300">
        <Info className="mt-0.5 h-3.5 w-3.5 shrink-0 text-indigo-400" aria-hidden="true" />
        <span>{summary || 'No recalled memory explanation recorded for this item.'}</span>
      </p>
      {contributingAgents && contributingAgents.length > 0 && (
        <div className="mt-2 flex flex-wrap gap-1">
          {contributingAgents.map((agent) => (
            <span
              key={agent}
              className="rounded-md border border-slate-700/80 bg-slate-900/70 px-1.5 py-0.5 text-[10px] text-slate-300"
            >
              {agent}
            </span>
          ))}
        </div>
      )}
    </div>
  )
}

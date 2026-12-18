import { useCallback, useEffect, useState } from 'react'
import { CalendarDays, Info, Plus, Trash2 } from 'lucide-react'
import { useToast } from '../contexts/ToastContext'
import { apiClient, extractApiError } from '../services/api'
import type { ScheduleItem } from '../types/api'

const PLATFORM_BADGES: Record<string, string> = {
  Instagram: 'border-pink-500/40 bg-pink-500/15 text-pink-200',
  YouTube: 'border-red-500/40 bg-red-500/15 text-red-200',
  LinkedIn: 'border-blue-500/40 bg-blue-500/15 text-blue-200',
  X: 'border-slate-500/40 bg-slate-500/20 text-slate-200',
  Facebook: 'border-indigo-500/40 bg-indigo-500/15 text-indigo-200',
}

export function CalendarPage() {
  const { showToast } = useToast()
  const [items, setItems] = useState<ScheduleItem[]>([])
  const [recFreq, setRecFreq] = useState('3x per week')
  const [externalNote, setExternalNote] = useState('')
  const [viewMode, setViewMode] = useState<'weekly' | 'monthly'>('weekly')

  const [title, setTitle] = useState('')
  const [platform, setPlatform] = useState('Instagram')
  const [scheduledFor, setScheduledFor] = useState(
    new Date(Date.now() + 86400000).toISOString().slice(0, 16)
  )
  const [lifecycleStatus, setLifecycleStatus] = useState<'planned' | 'scheduled_internal'>(
    'scheduled_internal'
  )

  const loadCalendar = useCallback(async () => {
    try {
      const res = await apiClient.get<{
        items: ScheduleItem[]
        recommended_posting_frequency: string
        external_publishing_note: string
      }>('/calendar')
      setItems(res.data.items)
      setRecFreq(res.data.recommended_posting_frequency)
      setExternalNote(res.data.external_publishing_note)
    } catch (err) {
      showToast(extractApiError(err, 'Failed to load calendar'), 'error')
    }
  }, [showToast])

  useEffect(() => {
    void loadCalendar()
  }, [loadCalendar])

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!title.trim()) return
    try {
      await apiClient.post('/calendar', {
        title: title.trim(),
        platform,
        scheduled_for: new Date(scheduledFor).toISOString(),
        lifecycle_status: lifecycleStatus,
      })
      setTitle('')
      showToast('Added to CreatorOS Smart Calendar.', 'success')
      await loadCalendar()
    } catch (err) {
      showToast(extractApiError(err, 'Failed to create schedule'), 'error')
    }
  }

  const handleShiftDay = async (item: ScheduleItem, deltaDays: number) => {
    const nextDate = new Date(new Date(item.scheduled_for).getTime() + deltaDays * 86400000)
    try {
      await apiClient.patch(`/calendar/${item.id}`, {
        scheduled_for: nextDate.toISOString(),
      })
      showToast('Rescheduled item.', 'success')
      await loadCalendar()
    } catch (err) {
      showToast(extractApiError(err, 'Reschedule failed'), 'error')
    }
  }

  const handleDelete = async (id: number) => {
    try {
      await apiClient.delete(`/calendar/${id}`)
      showToast('Removed from calendar.', 'info')
      await loadCalendar()
    } catch (err) {
      showToast(extractApiError(err, 'Delete failed'), 'error')
    }
  }

  const horizonDays = viewMode === 'weekly' ? 7 : 30
  const cutoff = Date.now() + horizonDays * 86400000
  const visibleItems = items.filter(
    (it) => new Date(it.scheduled_for).getTime() <= cutoff
  )

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-white sm:text-3xl">Smart Content Calendar</h1>
          <p className="mt-1 text-sm text-slate-400">
            Recommended cadence: <strong className="text-indigo-300">{recFreq}</strong>
          </p>
        </div>
        <div className="inline-flex rounded-xl border border-slate-800 bg-slate-900/70 p-1">
          {(['weekly', 'monthly'] as const).map((m) => (
            <button
              key={m}
              type="button"
              onClick={() => setViewMode(m)}
              className={`rounded-lg px-3.5 py-1.5 text-xs font-semibold capitalize ${
                viewMode === m ? 'bg-indigo-600 text-white' : 'text-slate-400 hover:text-white'
              }`}
            >
              {m} View
            </button>
          ))}
        </div>
      </div>

      {externalNote && (
        <div className="flex items-center gap-2.5 rounded-2xl border border-blue-500/30 bg-blue-950/30 px-4 py-3 text-xs text-blue-100">
          <Info className="h-4 w-4 shrink-0 text-blue-400" aria-hidden="true" />
          <span>{externalNote}</span>
        </div>
      )}

      {/* Quick Add Form */}
      <form onSubmit={handleCreate} className="glass-panel grid gap-3 rounded-2xl p-5 sm:grid-cols-5 items-end">
        <div className="sm:col-span-2">
          <label htmlFor="cal-title" className="mb-1 block text-xs font-medium text-slate-300">
            Content Title
          </label>
          <input
            id="cal-title"
            type="text"
            required
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            placeholder="e.g. Telugu-English AI Viva Reel"
            className="w-full rounded-xl border border-slate-700 bg-slate-950/75 px-3 py-2 text-xs text-white"
          />
        </div>
        <div>
          <label htmlFor="cal-plat" className="mb-1 block text-xs font-medium text-slate-300">
            Platform
          </label>
          <select
            id="cal-plat"
            value={platform}
            onChange={(e) => setPlatform(e.target.value)}
            className="w-full rounded-xl border border-slate-700 bg-slate-950/75 px-3 py-2 text-xs text-white"
          >
            <option>Instagram</option>
            <option>YouTube</option>
            <option>LinkedIn</option>
            <option>X</option>
            <option>Facebook</option>
          </select>
        </div>
        <div>
          <label htmlFor="cal-date" className="mb-1 block text-xs font-medium text-slate-300">
            Date &amp; Time
          </label>
          <input
            id="cal-date"
            type="datetime-local"
            value={scheduledFor}
            onChange={(e) => setScheduledFor(e.target.value)}
            className="w-full rounded-xl border border-slate-700 bg-slate-950/75 px-3 py-2 text-xs text-white"
          />
        </div>
        <div className="flex gap-2">
          <select
            value={lifecycleStatus}
            onChange={(e) => setLifecycleStatus(e.target.value as 'planned' | 'scheduled_internal')}
            aria-label="Schedule status"
            className="rounded-xl border border-slate-700 bg-slate-950/75 px-2.5 py-2 text-xs text-white"
          >
            <option value="planned">Planned</option>
            <option value="scheduled_internal">Scheduled Internal</option>
          </select>
          <button
            type="submit"
            className="inline-flex items-center gap-1 rounded-xl bg-indigo-600 px-3.5 py-2 text-xs font-semibold text-white hover:bg-indigo-500"
          >
            <Plus className="h-3.5 w-3.5" aria-hidden="true" />
            Add
          </button>
        </div>
      </form>

      {/* Schedule Grid */}
      <section className="glass-panel rounded-3xl p-6">
        <h2 className="mb-4 flex items-center gap-2 text-base font-semibold text-white">
          <CalendarDays className="h-4 w-4 text-indigo-400" aria-hidden="true" />
          {viewMode === 'weekly' ? 'Next 7 Days' : 'Next 30 Days'} ({visibleItems.length} items)
        </h2>
        {visibleItems.length === 0 ? (
          <p className="text-xs text-slate-400">No items scheduled in this horizon yet.</p>
        ) : (
          <div className="grid gap-3 md:grid-cols-2 lg:grid-cols-3">
            {visibleItems.map((it) => (
              <div key={it.id} className="glass-panel-subtle flex flex-col justify-between gap-3 rounded-2xl p-4 text-xs">
                <div>
                  <div className="flex items-center justify-between gap-2">
                    <span
                      className={`rounded-full border px-2 py-0.5 text-[10px] font-medium ${
                        PLATFORM_BADGES[it.platform] || 'border-slate-700 bg-slate-800 text-slate-200'
                      }`}
                    >
                      {it.platform}
                    </span>
                    <span className="rounded bg-slate-800 px-2 py-0.5 text-[10px] text-slate-300">
                      {it.lifecycle_status}
                    </span>
                  </div>
                  <div className="mt-2 font-semibold text-white">{it.title}</div>
                  <div className="mt-1 text-[11px] text-slate-400">
                    {new Date(it.scheduled_for).toLocaleString()}
                  </div>
                </div>
                <div className="flex items-center justify-between gap-2 border-t border-slate-800 pt-2">
                  <div className="flex gap-1.5">
                    <button
                      type="button"
                      onClick={() => handleShiftDay(it, -1)}
                      className="rounded border border-slate-700 px-2 py-1 text-[10px] text-slate-300 hover:bg-slate-800"
                    >
                      -1d
                    </button>
                    <button
                      type="button"
                      onClick={() => handleShiftDay(it, 1)}
                      className="rounded border border-slate-700 px-2 py-1 text-[10px] text-slate-300 hover:bg-slate-800"
                    >
                      +1d
                    </button>
                  </div>
                  <button
                    type="button"
                    onClick={() => handleDelete(it.id)}
                    aria-label="Delete calendar item"
                    className="rounded p-1 text-rose-300 hover:bg-rose-500/15"
                  >
                    <Trash2 className="h-3.5 w-3.5" aria-hidden="true" />
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </section>
    </div>
  )
}

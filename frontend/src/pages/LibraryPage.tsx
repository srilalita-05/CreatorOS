import { useCallback, useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { AlertTriangle, Archive, CalendarPlus, Check, History, Search, Trash2, Video } from 'lucide-react'
import { MemoryUsedBadge } from '../components/MemoryUsedBadge'
import { useToast } from '../contexts/ToastContext'
import { apiClient, extractApiError } from '../services/api'
import type { ContentDetailResponse, ContentItem } from '../types/api'

export function LibraryPage() {
  const { showToast } = useToast()
  const navigate = useNavigate()

  const [items, setItems] = useState<ContentItem[]>([])
  const [loading, setLoading] = useState(true)
  const [q, setQ] = useState('')
  const [platformFilter, setPlatformFilter] = useState('')
  const [statusFilter, setStatusFilter] = useState('')
  const [selectedDetail, setSelectedDetail] = useState<ContentDetailResponse | null>(null)

  const loadLibrary = useCallback(async () => {
    setLoading(true)
    try {
      const res = await apiClient.get<ContentItem[]>('/content', {
        params: {
          q: q.trim() || undefined,
          platform: platformFilter || undefined,
          status: statusFilter || undefined,
        },
      })
      setItems(res.data)
    } catch (err) {
      showToast(extractApiError(err, 'Failed to load Content Library'), 'error')
    } finally {
      setLoading(false)
    }
  }, [q, platformFilter, statusFilter, showToast])

  useEffect(() => {
    void loadLibrary()
  }, [loadLibrary])

  const handleOpenDetail = async (id: number) => {
    try {
      const res = await apiClient.get<ContentDetailResponse>(`/content/${id}`)
      setSelectedDetail(res.data)
    } catch (err) {
      showToast(extractApiError(err, 'Could not load content detail'), 'error')
    }
  }

  const handleStatusChange = async (id: number, status: 'draft' | 'approved' | 'archived') => {
    try {
      await apiClient.patch(`/content/${id}`, {
        status,
        change_summary: `Status updated to ${status}`,
      })
      showToast(`Content marked as ${status}.`, 'success')
      await loadLibrary()
      if (selectedDetail?.id === id) {
        await handleOpenDetail(id)
      }
    } catch (err) {
      showToast(extractApiError(err, 'Status update failed'), 'error')
    }
  }

  const handleDelete = async (id: number) => {
    try {
      await apiClient.delete(`/content/${id}`)
      showToast('Content item deleted.', 'info')
      if (selectedDetail?.id === id) setSelectedDetail(null)
      await loadLibrary()
    } catch (err) {
      showToast(extractApiError(err, 'Delete failed'), 'error')
    }
  }

  const handleSendToCalendar = async (item: ContentItem) => {
    const tomorrow = new Date(Date.now() + 86400000).toISOString()
    try {
      await apiClient.post('/calendar', {
        content_item_id: item.id,
        title: item.title,
        platform: item.platform,
        scheduled_for: tomorrow,
        lifecycle_status: 'scheduled_internal',
        notes: 'Scheduled from Content Library',
      })
      showToast('Added to Smart Calendar (internal schedule)!', 'success')
      navigate('/calendar')
    } catch (err) {
      showToast(extractApiError(err, 'Failed to schedule item'), 'error')
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white sm:text-3xl">Content Library</h1>
        <p className="mt-1 text-sm text-slate-400">
          Manage drafts, approved posts, version history, duplicate checks, and cross-platform reuse suggestions.
        </p>
      </div>

      {/* Filters */}
      <div className="glass-panel grid gap-3 rounded-2xl p-4 sm:grid-cols-4">
        <div className="relative sm:col-span-2">
          <Search className="pointer-events-none absolute left-3 top-2.5 h-4 w-4 text-slate-400" aria-hidden="true" />
          <input
            type="text"
            value={q}
            onChange={(e) => setQ(e.target.value)}
            placeholder="Search titles, scripts, or topics…"
            className="w-full rounded-xl border border-slate-700 bg-slate-950/75 py-2 pl-9 pr-3 text-xs text-white"
          />
        </div>
        <select
          value={platformFilter}
          onChange={(e) => setPlatformFilter(e.target.value)}
          aria-label="Filter by platform"
          className="rounded-xl border border-slate-700 bg-slate-950/75 px-3 py-2 text-xs text-white"
        >
          <option value="">All Platforms</option>
          <option value="Instagram">Instagram</option>
          <option value="YouTube">YouTube</option>
          <option value="LinkedIn">LinkedIn</option>
          <option value="X">X</option>
          <option value="Facebook">Facebook</option>
        </select>
        <select
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value)}
          aria-label="Filter by status"
          className="rounded-xl border border-slate-700 bg-slate-950/75 px-3 py-2 text-xs text-white"
        >
          <option value="">All Statuses</option>
          <option value="draft">Drafts</option>
          <option value="approved">Approved</option>
          <option value="archived">Archived</option>
        </select>
      </div>

      <div className="grid gap-6 lg:grid-cols-3">
        <div className="space-y-3 lg:col-span-2">
          {loading ? (
            <div className="glass-panel rounded-2xl p-6 text-xs text-slate-400">Loading library…</div>
          ) : items.length === 0 ? (
            <div className="glass-panel rounded-2xl p-8 text-center text-xs text-slate-400">
              No content matches your filter. Create drafts in AI Content Studio.
            </div>
          ) : (
            items.map((item) => (
              <div
                key={item.id}
                className={`glass-panel space-y-3 rounded-2xl p-5 transition-colors ${
                  selectedDetail?.id === item.id ? 'border-indigo-500/60' : ''
                }`}
              >
                <div className="flex flex-wrap items-start justify-between gap-2">
                  <div>
                    <button
                      type="button"
                      onClick={() => handleOpenDetail(item.id)}
                      className="text-left text-base font-bold text-white hover:text-indigo-300"
                    >
                      {item.title}
                    </button>
                    <div className="mt-1 flex flex-wrap items-center gap-2 text-[11px] text-slate-400">
                      <span>{item.platform}</span>
                      <span>·</span>
                      <span>{item.content_type}</span>
                      <span>·</span>
                      <span>{item.language}</span>
                      {item.is_demo && (
                        <span className="rounded bg-violet-500/20 px-1.5 py-0.5 text-violet-200">
                          Demo
                        </span>
                      )}
                    </div>
                  </div>
                  <span className="rounded-full border border-slate-700 bg-slate-900 px-2.5 py-0.5 text-[11px] font-medium capitalize text-indigo-200">
                    {item.status}
                  </span>
                </div>

                {item.hook && <p className="text-xs italic text-slate-300">&ldquo;{item.hook}&rdquo;</p>}

                {item.duplicate_warning && (
                  <div className="flex items-center gap-1.5 rounded-lg border border-amber-500/35 bg-amber-500/10 px-3 py-1.5 text-[11px] text-amber-200">
                    <AlertTriangle className="h-3.5 w-3.5 shrink-0" aria-hidden="true" />
                    {item.duplicate_warning}
                  </div>
                )}

                {item.reuse_suggestion && (
                  <div className="text-[11px] text-blue-300">Reuse tip: {item.reuse_suggestion}</div>
                )}

                <div className="flex flex-wrap items-center gap-2 pt-1">
                  <button
                    type="button"
                    onClick={() => handleOpenDetail(item.id)}
                    className="inline-flex items-center gap-1 rounded-lg border border-slate-700 bg-slate-900 px-2.5 py-1 text-[11px] text-slate-200 hover:bg-slate-800"
                  >
                    <History className="h-3 w-3" aria-hidden="true" />
                    Versions &amp; Detail
                  </button>
                  <button
                    type="button"
                    onClick={() => handleStatusChange(item.id, 'approved')}
                    className="inline-flex items-center gap-1 rounded-lg border border-emerald-500/35 bg-emerald-500/15 px-2.5 py-1 text-[11px] text-emerald-200 hover:bg-emerald-500/25"
                  >
                    <Check className="h-3 w-3" aria-hidden="true" />
                    Approve
                  </button>
                  <button
                    type="button"
                    onClick={() => handleSendToCalendar(item)}
                    className="inline-flex items-center gap-1 rounded-lg border border-blue-500/35 bg-blue-500/15 px-2.5 py-1 text-[11px] text-blue-200 hover:bg-blue-500/25"
                  >
                    <CalendarPlus className="h-3 w-3" aria-hidden="true" />
                    Schedule
                  </button>
                  <button
                    type="button"
                    onClick={() => navigate(`/video?contentId=${item.id}&tab=producer`)}
                    className="inline-flex items-center gap-1 rounded-lg border border-indigo-500/35 bg-indigo-500/15 px-2.5 py-1 text-[11px] text-indigo-200 hover:bg-indigo-500/25"
                  >
                    <Video className="h-3 w-3" aria-hidden="true" />
                    Produce Video
                  </button>
                  <button
                    type="button"
                    onClick={() => handleStatusChange(item.id, 'archived')}
                    className="inline-flex items-center gap-1 rounded-lg border border-slate-700 px-2.5 py-1 text-[11px] text-slate-300 hover:bg-slate-800"
                  >
                    <Archive className="h-3 w-3" aria-hidden="true" />
                    Archive
                  </button>
                  <button
                    type="button"
                    onClick={() => handleDelete(item.id)}
                    className="inline-flex items-center gap-1 rounded-lg border border-rose-500/30 px-2.5 py-1 text-[11px] text-rose-300 hover:bg-rose-500/15"
                  >
                    <Trash2 className="h-3 w-3" aria-hidden="true" />
                    Delete
                  </button>
                </div>
              </div>
            ))
          )}
        </div>

        {/* Detail & Version History */}
        <div className="glass-panel rounded-2xl p-5">
          {!selectedDetail ? (
            <div className="py-12 text-center text-xs text-slate-400">
              Select any item to inspect full script, memory attribution, and editing version history.
            </div>
          ) : (
            <div className="space-y-4">
              <h2 className="text-base font-bold text-white">{selectedDetail.title}</h2>
              <MemoryUsedBadge
                summary={selectedDetail.memory_used_summary}
                generationSource={selectedDetail.generation_source}
                contributingAgents={selectedDetail.contributing_agents}
              />
              <div className="rounded-xl bg-slate-950/75 p-3 text-xs whitespace-pre-wrap text-slate-200">
                {selectedDetail.body}
              </div>
              <div>
                <h3 className="mb-2 text-xs font-semibold uppercase tracking-wider text-indigo-300">
                  Editing History ({selectedDetail.versions.length})
                </h3>
                <ul className="space-y-2">
                  {selectedDetail.versions.map((v) => (
                    <li key={v.id} className="glass-panel-subtle rounded-xl p-2.5 text-[11px]">
                      <div className="flex justify-between font-semibold text-white">
                        <span>v{v.version_number}</span>
                        <span className="text-slate-400">{v.created_by_agent}</span>
                      </div>
                      <div className="mt-0.5 text-slate-400">{v.change_summary}</div>
                    </li>
                  ))}
                </ul>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

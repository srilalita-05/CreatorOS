import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import {
  Check,
  Lightbulb,
  MessageSquarePlus,
  RefreshCw,
  Save,
  Sparkles,
  ThumbsDown,
  ThumbsUp,
  Video,
  Wand2,
} from 'lucide-react'
import { AgentPipelineGraph } from '../components/AgentPipelineGraph'
import { AudioNarrationPanel } from '../components/AudioNarrationPanel'
import { MemoryUsedBadge } from '../components/MemoryUsedBadge'
import { useToast } from '../contexts/ToastContext'
import { apiClient, extractApiError } from '../services/api'
import type { AgentRunItem, ContentIdeaItem, ContentItem } from '../types/api'

const PLATFORMS = ['Instagram', 'YouTube', 'LinkedIn', 'X', 'Facebook']
const FORMATS = ['Reel Script', 'YouTube Outline', 'LinkedIn Post', 'X Thread', 'Caption Pack']

export function StudioPage() {
  const { showToast } = useToast()
  const navigate = useNavigate()

  const [topic, setTopic] = useState('')
  const [selectedPlatforms, setSelectedPlatforms] = useState<string[]>([
    'Instagram',
    'YouTube',
    'LinkedIn',
    'X',
  ])
  const [contentFormat, setContentFormat] = useState('Reel Script')
  const [language, setLanguage] = useState('')
  const [tone, setTone] = useState('')
  const [allowPreviewFallback, setAllowPreviewFallback] = useState(false)

  const [ideas, setIdeas] = useState<ContentIdeaItem[]>([])
  const [generatingIdeas, setGeneratingIdeas] = useState(false)

  const [generatedItems, setGeneratedItems] = useState<ContentItem[]>([])
  const [activeItemIdx, setActiveItemIdx] = useState(0)
  const [latestRun, setLatestRun] = useState<AgentRunItem | null>(null)
  const [generatingContent, setGeneratingContent] = useState(false)

  // Editable draft fields
  const [editTitle, setEditTitle] = useState('')
  const [editHook, setEditHook] = useState('')
  const [editBody, setEditBody] = useState('')
  const [editCta, setEditCta] = useState('')
  const [editHashtags, setEditHashtags] = useState('')
  const [savingEdit, setSavingEdit] = useState(false)
  const [regenLoading, setRegenLoading] = useState<string | null>(null)

  // Feedback form
  const [rating, setRating] = useState(5)
  const [verdict, setVerdict] = useState<'accepted' | 'edited' | 'rejected'>('accepted')
  const [whatWorked, setWhatWorked] = useState('')
  const [whatToImprove, setWhatToImprove] = useState('')
  const [directiveText, setDirectiveText] = useState('')
  const [submittingFb, setSubmittingFb] = useState(false)

  const activeItem = generatedItems[activeItemIdx] || null

  useEffect(() => {
    async function loadIdeas() {
      try {
        const res = await apiClient.get<ContentIdeaItem[]>('/content/ideas')
        setIdeas(res.data)
      } catch {
        // Ignore initial fetch errors
      }
    }
    void loadIdeas()
  }, [])

  useEffect(() => {
    if (!activeItem) return
    setEditTitle(activeItem.title)
    setEditHook(activeItem.hook)
    setEditBody(activeItem.body)
    setEditCta(activeItem.cta)
    setEditHashtags(activeItem.hashtags.join(' '))
  }, [activeItem])

  const togglePlatform = (p: string) => {
    setSelectedPlatforms((prev) =>
      prev.includes(p) ? (prev.length > 1 ? prev.filter((x) => x !== p) : prev) : [...prev, p]
    )
  }

  const handleGenerateIdeas = async () => {
    setGeneratingIdeas(true)
    try {
      const res = await apiClient.post<{ ideas: ContentIdeaItem[]; agent_run: AgentRunItem }>(
        '/content/ideas/generate',
        {
          topic_focus: topic.trim() || 'High-retention ideas aligned with creator preferences',
          platforms: selectedPlatforms,
          allow_preview_fallback: allowPreviewFallback,
        }
      )
      setIdeas((prev) => [...res.data.ideas, ...prev])
      setLatestRun(res.data.agent_run)
      showToast(`Generated ${res.data.ideas.length} memory-aware ideas.`, 'success')
    } catch (err) {
      showToast(extractApiError(err, 'Failed to generate ideas'), 'error')
    } finally {
      setGeneratingIdeas(false)
    }
  }

  const handleIdeaDecision = async (ideaId: number, status: 'accepted' | 'rejected') => {
    try {
      const res = await apiClient.patch<ContentIdeaItem>(`/content/ideas/${ideaId}`, {
        status,
        rejection_reason:
          status === 'rejected' ? 'Creator prefers fresher or more practical angle' : undefined,
      })
      setIdeas((prev) => prev.map((i) => (i.id === ideaId ? res.data : i)))
      showToast(
        status === 'rejected'
          ? 'Idea rejected & stored in memory so future runs avoid repeating it.'
          : 'Idea accepted! Topic loaded into studio.',
        'info'
      )
      if (status === 'accepted') {
        setTopic(res.data.title)
      }
    } catch (err) {
      showToast(extractApiError(err, 'Could not update idea'), 'error')
    }
  }

  const handleGenerateContent = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!topic.trim()) {
      showToast('Enter a topic or idea first.', 'error')
      return
    }
    setGeneratingContent(true)
    try {
      const res = await apiClient.post<{
        items: ContentItem[]
        agent_run: AgentRunItem
      }>('/content/generate', {
        topic: topic.trim(),
        platforms: selectedPlatforms,
        content_format: contentFormat,
        language: language.trim() || null,
        tone: tone.trim() || null,
        include_platform_adaptation: selectedPlatforms.length > 1,
        allow_preview_fallback: allowPreviewFallback,
      })
      setGeneratedItems(res.data.items)
      setActiveItemIdx(0)
      setLatestRun(res.data.agent_run)
      showToast(`Generated ${res.data.items.length} tailored content item(s).`, 'success')
    } catch (err) {
      showToast(extractApiError(err, 'Content generation failed'), 'error')
    } finally {
      setGeneratingContent(false)
    }
  }

  const handleSaveItem = async (newStatus?: 'draft' | 'approved') => {
    if (!activeItem) return
    setSavingEdit(true)
    try {
      const res = await apiClient.patch<ContentItem>(`/content/${activeItem.id}`, {
        title: editTitle,
        hook: editHook,
        body: editBody,
        cta: editCta,
        hashtags: editHashtags
          .split(/\s+/)
          .map((t) => t.trim())
          .filter(Boolean),
        status: newStatus || activeItem.status,
        change_summary: newStatus === 'approved' ? 'Approved in AI Content Studio' : 'Edited in AI Content Studio',
      })
      setGeneratedItems((prev) => prev.map((it) => (it.id === res.data.id ? res.data : it)))
      showToast(
        newStatus === 'approved' ? 'Content approved & version snapshot saved!' : 'Draft saved with version history.',
        'success'
      )
    } catch (err) {
      showToast(extractApiError(err, 'Failed to save changes'), 'error')
    } finally {
      setSavingEdit(false)
    }
  }

  const handleRegenerateSection = async (section: 'hook' | 'body' | 'cta' | 'hashtags') => {
    if (!activeItem) return
    setRegenLoading(section)
    try {
      const res = await apiClient.post<ContentItem>(`/content/${activeItem.id}/regenerate-section`, {
        section,
        instruction: 'Make this sharper, more conversational, and aligned with my recalled creator preferences',
        allow_preview_fallback: allowPreviewFallback,
      })
      setGeneratedItems((prev) => prev.map((it) => (it.id === res.data.id ? res.data : it)))
      showToast(`Regenerated ${section} and created new version.`, 'success')
    } catch (err) {
      showToast(extractApiError(err, `Failed to regenerate ${section}`), 'error')
    } finally {
      setRegenLoading(null)
    }
  }

  const handleSubmitFeedback = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!activeItem) return
    setSubmittingFb(true)
    try {
      const res = await apiClient.post<{ retained_in_memory: boolean; memory_status_note: string }>(
        `/content/${activeItem.id}/feedback`,
        {
          rating,
          verdict,
          what_worked: whatWorked,
          what_to_improve: whatToImprove,
          directive_text: directiveText,
        }
      )
      showToast(
        res.data.retained_in_memory
          ? 'Feedback retained into Hindsight memory for future sessions!'
          : `Feedback saved to learning history (${res.data.memory_status_note}).`,
        'success'
      )
      setWhatWorked('')
      setWhatToImprove('')
      setDirectiveText('')
    } catch (err) {
      showToast(extractApiError(err, 'Failed to submit feedback'), 'error')
    } finally {
      setSubmittingFb(false)
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-white sm:text-3xl">AI Content Studio</h1>
          <p className="mt-1 text-sm text-slate-400">
            Memory-powered idea discovery, script generation, and cross-platform adaptation.
          </p>
        </div>

        <label className="flex cursor-pointer items-center gap-2 rounded-xl border border-slate-700/80 bg-slate-900/60 px-3 py-2 text-xs text-slate-300">
          <input
            type="checkbox"
            checked={allowPreviewFallback}
            onChange={(e) => setAllowPreviewFallback(e.target.checked)}
            className="rounded border-slate-600 accent-indigo-500"
          />
          <span>Offline preview fallback</span>
        </label>
      </div>

      {/* Prompt & Platform Selector */}
      <form onSubmit={handleGenerateContent} className="glass-panel space-y-5 rounded-3xl p-6">
        <div className="grid gap-4 lg:grid-cols-3">
          <div className="lg:col-span-2">
            <label htmlFor="studio-topic" className="mb-1.5 block text-xs font-medium text-slate-300">
              Topic or Core Idea *
            </label>
            <input
              id="studio-topic"
              type="text"
              value={topic}
              onChange={(e) => setTopic(e.target.value)}
              placeholder="e.g. How college students can use AI tools to prepare for viva & assignments faster"
              className="w-full rounded-xl border border-slate-700 bg-slate-950/75 px-4 py-2.5 text-sm text-white placeholder:text-slate-500 focus-visible:border-indigo-400"
            />
          </div>
          <div>
            <label htmlFor="studio-format" className="mb-1.5 block text-xs font-medium text-slate-300">
              Primary Content Format
            </label>
            <select
              id="studio-format"
              value={contentFormat}
              onChange={(e) => setContentFormat(e.target.value)}
              className="w-full rounded-xl border border-slate-700 bg-slate-950/75 px-3.5 py-2.5 text-sm text-white"
            >
              {FORMATS.map((f) => (
                <option key={f} value={f}>
                  {f}
                </option>
              ))}
            </select>
          </div>
        </div>

        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          <div>
            <span className="mb-1.5 block text-xs font-medium text-slate-300">
              Target Platforms (multi-select for cross-platform package)
            </span>
            <div className="flex flex-wrap gap-1.5">
              {PLATFORMS.map((p) => {
                const active = selectedPlatforms.includes(p)
                return (
                  <button
                    key={p}
                    type="button"
                    onClick={() => togglePlatform(p)}
                    className={`rounded-lg border px-2.5 py-1.5 text-xs font-medium transition-colors ${
                      active
                        ? 'border-indigo-500 bg-indigo-500/20 text-white'
                        : 'border-slate-700 bg-slate-900/60 text-slate-400 hover:text-white'
                    }`}
                  >
                    {p}
                  </button>
                )
              })}
            </div>
          </div>

          <div>
            <label htmlFor="studio-lang" className="mb-1.5 block text-xs font-medium text-slate-300">
              Language Override (optional — defaults to memory)
            </label>
            <input
              id="studio-lang"
              type="text"
              value={language}
              onChange={(e) => setLanguage(e.target.value)}
              placeholder="Leave blank to use Hindsight memory"
              className="w-full rounded-xl border border-slate-700 bg-slate-950/75 px-3.5 py-2 text-xs text-white"
            />
          </div>

          <div>
            <label htmlFor="studio-tone" className="mb-1.5 block text-xs font-medium text-slate-300">
              Tone Override (optional)
            </label>
            <input
              id="studio-tone"
              type="text"
              value={tone}
              onChange={(e) => setTone(e.target.value)}
              placeholder="Leave blank to use creator tone"
              className="w-full rounded-xl border border-slate-700 bg-slate-950/75 px-3.5 py-2 text-xs text-white"
            />
          </div>
        </div>

        <div className="flex flex-wrap items-center gap-3 pt-1">
          <button
            type="submit"
            disabled={generatingContent}
            className="inline-flex items-center gap-2 rounded-xl bg-gradient-to-r from-indigo-600 via-blue-600 to-violet-600 px-5 py-2.5 text-xs font-semibold text-white shadow-lg shadow-indigo-600/25 hover:opacity-95 disabled:opacity-60"
          >
            <Wand2 className="h-4 w-4" aria-hidden="true" />
            {generatingContent ? 'Orchestrating Agents…' : 'Generate Tailored Content Package'}
          </button>

          <button
            type="button"
            onClick={handleGenerateIdeas}
            disabled={generatingIdeas}
            className="inline-flex items-center gap-2 rounded-xl border border-indigo-500/40 bg-indigo-500/15 px-4 py-2.5 text-xs font-semibold text-indigo-100 hover:bg-indigo-500/25 disabled:opacity-60"
          >
            <Lightbulb className="h-4 w-4 text-amber-300" aria-hidden="true" />
            {generatingIdeas ? 'Researching Ideas…' : 'Discover Memory-Aware Ideas'}
          </button>
        </div>
      </form>

      {latestRun && <AgentPipelineGraph run={latestRun} />}

      {/* Generated Platform Tabs + Editor + Feedback */}
      {generatedItems.length > 0 && activeItem && (
        <section className="grid gap-6 lg:grid-cols-3">
          <div className="glass-panel space-y-4 rounded-3xl p-6 lg:col-span-2">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="flex flex-wrap gap-2">
                {generatedItems.map((it, idx) => (
                  <button
                    key={it.id}
                    type="button"
                    onClick={() => setActiveItemIdx(idx)}
                    className={`rounded-xl border px-3 py-1.5 text-xs font-semibold transition-colors ${
                      idx === activeItemIdx
                        ? 'border-blue-500 bg-blue-500/20 text-white'
                        : 'border-slate-700 bg-slate-900/60 text-slate-400 hover:text-white'
                    }`}
                  >
                    {it.platform} · {it.content_type}
                  </button>
                ))}
              </div>
              <span className="rounded-full bg-slate-800 px-2.5 py-1 text-[11px] font-medium text-indigo-300">
                Status: {activeItem.status}
              </span>
            </div>

            <MemoryUsedBadge
              summary={activeItem.memory_used_summary}
              generationSource={activeItem.generation_source}
              contributingAgents={activeItem.contributing_agents}
            />

            <div className="space-y-4">
              <div>
                <label htmlFor="edit-title" className="mb-1 block text-xs font-medium text-slate-300">
                  Title
                </label>
                <input
                  id="edit-title"
                  type="text"
                  value={editTitle}
                  onChange={(e) => setEditTitle(e.target.value)}
                  className="w-full rounded-xl border border-slate-700 bg-slate-950/75 px-3.5 py-2 text-sm font-semibold text-white"
                />
              </div>

              <div>
                <div className="mb-1 flex items-center justify-between">
                  <label htmlFor="edit-hook" className="text-xs font-medium text-slate-300">
                    Opening Hook
                  </label>
                  <button
                    type="button"
                    onClick={() => handleRegenerateSection('hook')}
                    disabled={regenLoading === 'hook'}
                    className="inline-flex items-center gap-1 text-[11px] text-indigo-300 hover:text-indigo-200"
                  >
                    <RefreshCw className={`h-3 w-3 ${regenLoading === 'hook' ? 'animate-spin' : ''}`} aria-hidden="true" />
                    Regenerate Hook
                  </button>
                </div>
                <textarea
                  id="edit-hook"
                  rows={2}
                  value={editHook}
                  onChange={(e) => setEditHook(e.target.value)}
                  className="w-full rounded-xl border border-slate-700 bg-slate-950/75 px-3.5 py-2 text-sm text-white"
                />
              </div>

              <div>
                <div className="mb-1 flex items-center justify-between">
                  <label htmlFor="edit-body" className="text-xs font-medium text-slate-300">
                    Script / Post Body
                  </label>
                  <button
                    type="button"
                    onClick={() => handleRegenerateSection('body')}
                    disabled={regenLoading === 'body'}
                    className="inline-flex items-center gap-1 text-[11px] text-indigo-300 hover:text-indigo-200"
                  >
                    <RefreshCw className={`h-3 w-3 ${regenLoading === 'body' ? 'animate-spin' : ''}`} aria-hidden="true" />
                    Regenerate Body
                  </button>
                </div>
                <textarea
                  id="edit-body"
                  rows={8}
                  value={editBody}
                  onChange={(e) => setEditBody(e.target.value)}
                  className="w-full rounded-xl border border-slate-700 bg-slate-950/75 px-3.5 py-2.5 text-sm leading-relaxed text-slate-100"
                />
              </div>

              <div className="grid gap-4 sm:grid-cols-2">
                <div>
                  <div className="mb-1 flex items-center justify-between">
                    <label htmlFor="edit-cta" className="text-xs font-medium text-slate-300">
                      Call to Action
                    </label>
                    <button
                      type="button"
                      onClick={() => handleRegenerateSection('cta')}
                      disabled={regenLoading === 'cta'}
                      className="inline-flex items-center gap-1 text-[11px] text-indigo-300"
                    >
                      <RefreshCw className={`h-3 w-3 ${regenLoading === 'cta' ? 'animate-spin' : ''}`} aria-hidden="true" />
                      Regenerate
                    </button>
                  </div>
                  <input
                    id="edit-cta"
                    type="text"
                    value={editCta}
                    onChange={(e) => setEditCta(e.target.value)}
                    className="w-full rounded-xl border border-slate-700 bg-slate-950/75 px-3.5 py-2 text-xs text-white"
                  />
                </div>
                <div>
                  <div className="mb-1 flex items-center justify-between">
                    <label htmlFor="edit-tags" className="text-xs font-medium text-slate-300">
                      Hashtags
                    </label>
                    <button
                      type="button"
                      onClick={() => handleRegenerateSection('hashtags')}
                      disabled={regenLoading === 'hashtags'}
                      className="inline-flex items-center gap-1 text-[11px] text-indigo-300"
                    >
                      <RefreshCw className={`h-3 w-3 ${regenLoading === 'hashtags' ? 'animate-spin' : ''}`} aria-hidden="true" />
                      Regenerate
                    </button>
                  </div>
                  <input
                    id="edit-tags"
                    type="text"
                    value={editHashtags}
                    onChange={(e) => setEditHashtags(e.target.value)}
                    className="w-full rounded-xl border border-slate-700 bg-slate-950/75 px-3.5 py-2 text-xs text-white"
                  />
                </div>
              </div>

              <div className="flex flex-wrap gap-3 pt-2">
                <button
                  type="button"
                  onClick={() => handleSaveItem('draft')}
                  disabled={savingEdit}
                  className="inline-flex items-center gap-1.5 rounded-xl border border-slate-700 bg-slate-900 px-4 py-2 text-xs font-semibold text-white hover:bg-slate-800"
                >
                  <Save className="h-3.5 w-3.5" aria-hidden="true" />
                  Save Draft Version
                </button>
                <button
                  type="button"
                  onClick={() => handleSaveItem('approved')}
                  disabled={savingEdit}
                  className="inline-flex items-center gap-1.5 rounded-xl bg-emerald-600 px-4 py-2 text-xs font-semibold text-white hover:bg-emerald-500"
                >
                  <Check className="h-3.5 w-3.5" aria-hidden="true" />
                  Approve Content
                </button>
                <button
                  type="button"
                  onClick={() => navigate(`/video?contentId=${activeItem.id}&tab=producer`)}
                  className="inline-flex items-center gap-1.5 rounded-xl border border-indigo-500/40 bg-indigo-500/15 px-4 py-2 text-xs font-semibold text-indigo-100 hover:bg-indigo-500/25"
                >
                  <Video className="h-3.5 w-3.5" aria-hidden="true" />
                  Produce Video with Stock Footage
                </button>
              </div>

              <AudioNarrationPanel
                key={activeItem.id}
                compact
                contentItemId={activeItem.id}
                initialTitle={editTitle}
                initialText={[editHook, editBody, editCta]
                  .map((p) => p.trim())
                  .filter(Boolean)
                  .join('\n\n')}
                preferredLanguageHint={activeItem.language}
              />
            </div>
          </div>

          {/* Feedback -> Hindsight Retention */}
          <form onSubmit={handleSubmitFeedback} className="glass-panel space-y-4 rounded-3xl p-6">
            <div className="flex items-center gap-2 text-sm font-semibold text-white">
              <MessageSquarePlus className="h-4 w-4 text-violet-400" aria-hidden="true" />
              Teach Your Creator Agent
            </div>
            <p className="text-xs text-slate-400">
              Your feedback is retained in Hindsight memory so future drafts adapt automatically.
            </p>

            <div>
              <label htmlFor="fb-rating" className="mb-1 block text-xs font-medium text-slate-300">
                Rating (1–5): {rating}/5
              </label>
              <input
                id="fb-rating"
                type="range"
                min={1}
                max={5}
                value={rating}
                onChange={(e) => setRating(Number(e.target.value))}
                className="w-full accent-indigo-500"
              />
            </div>

            <div>
              <span className="mb-1.5 block text-xs font-medium text-slate-300">Verdict</span>
              <div className="grid grid-cols-3 gap-1.5">
                {(['accepted', 'edited', 'rejected'] as const).map((v) => (
                  <button
                    key={v}
                    type="button"
                    onClick={() => setVerdict(v)}
                    className={`rounded-lg border py-1.5 text-xs font-medium capitalize ${
                      verdict === v
                        ? 'border-indigo-500 bg-indigo-500/20 text-white'
                        : 'border-slate-700 bg-slate-900/60 text-slate-400'
                    }`}
                  >
                    {v}
                  </button>
                ))}
              </div>
            </div>

            <div>
              <label htmlFor="fb-worked" className="mb-1 block text-xs font-medium text-slate-300">
                What worked well?
              </label>
              <input
                id="fb-worked"
                type="text"
                value={whatWorked}
                onChange={(e) => setWhatWorked(e.target.value)}
                placeholder="e.g. Opening hook felt natural"
                className="w-full rounded-xl border border-slate-700 bg-slate-950/75 px-3 py-2 text-xs text-white"
              />
            </div>

            <div>
              <label htmlFor="fb-improve" className="mb-1 block text-xs font-medium text-slate-300">
                What should change?
              </label>
              <input
                id="fb-improve"
                type="text"
                value={whatToImprove}
                onChange={(e) => setWhatToImprove(e.target.value)}
                placeholder="e.g. Skip overly technical intros"
                className="w-full rounded-xl border border-slate-700 bg-slate-950/75 px-3 py-2 text-xs text-white"
              />
            </div>

            <div>
              <label htmlFor="fb-directive" className="mb-1 block text-xs font-medium text-slate-300">
                Memory Directive for Future Sessions
              </label>
              <textarea
                id="fb-directive"
                rows={3}
                value={directiveText}
                onChange={(e) => setDirectiveText(e.target.value)}
                placeholder="e.g. Use Telugu-English explanations and practical examples for college students."
                className="w-full rounded-xl border border-slate-700 bg-slate-950/75 px-3 py-2 text-xs text-white"
              />
            </div>

            <button
              type="submit"
              disabled={submittingFb}
              className="flex w-full items-center justify-center gap-2 rounded-xl bg-violet-600 px-4 py-2.5 text-xs font-semibold text-white hover:bg-violet-500 disabled:opacity-60"
            >
              <Sparkles className="h-3.5 w-3.5" aria-hidden="true" />
              {submittingFb ? 'Retaining Lesson…' : 'Save Feedback & Retain in Hindsight'}
            </button>
          </form>
        </section>
      )}

      {/* Discovered Ideas Feed */}
      <section className="glass-panel rounded-3xl p-6">
        <h2 className="mb-4 flex items-center gap-2 text-base font-semibold text-white">
          <Lightbulb className="h-4 w-4 text-amber-400" aria-hidden="true" />
          Idea Pipeline ({ideas.length})
        </h2>
        {ideas.length === 0 ? (
          <p className="text-xs text-slate-400">
            Click &ldquo;Discover Memory-Aware Ideas&rdquo; above to run the Research &amp; Strategy agents.
          </p>
        ) : (
          <div className="grid gap-3 md:grid-cols-2">
            {ideas.map((idea) => (
              <div key={idea.id} className="glass-panel-subtle flex flex-col justify-between gap-3 rounded-2xl p-4">
                <div>
                  <div className="flex items-start justify-between gap-2">
                    <div className="text-sm font-semibold text-white">{idea.title}</div>
                    <span className="shrink-0 rounded-full bg-indigo-500/20 px-2 py-0.5 text-[10px] text-indigo-200">
                      {idea.platform} · {idea.status}
                    </span>
                  </div>
                  <p className="mt-1 text-xs text-slate-400">{idea.relevance_explanation}</p>
                </div>
                <div className="flex items-center gap-2">
                  <button
                    type="button"
                    onClick={() => handleIdeaDecision(idea.id, 'accepted')}
                    className="inline-flex items-center gap-1 rounded-lg border border-emerald-500/40 bg-emerald-500/15 px-2.5 py-1 text-[11px] font-medium text-emerald-200 hover:bg-emerald-500/25"
                  >
                    <ThumbsUp className="h-3 w-3" aria-hidden="true" />
                    Accept & Use
                  </button>
                  <button
                    type="button"
                    onClick={() => handleIdeaDecision(idea.id, 'rejected')}
                    className="inline-flex items-center gap-1 rounded-lg border border-rose-500/35 bg-rose-500/10 px-2.5 py-1 text-[11px] font-medium text-rose-200 hover:bg-rose-500/20"
                  >
                    <ThumbsDown className="h-3 w-3" aria-hidden="true" />
                    Reject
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

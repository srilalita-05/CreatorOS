import { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import {
  AlertCircle,
  ArrowDown,
  ArrowUp,
  Check,
  ChevronDown,
  ChevronUp,
  Download,
  ExternalLink,
  Film,
  Layers,
  Loader2,
  Play,
  Plus,
  RefreshCw,
  Search,
  Sparkles,
  Trash2,
  Video,
  X,
} from 'lucide-react'
import { useToast } from '../contexts/ToastContext'
import {
  apiClient,
  downloadAuthorizedFile,
  extractApiError,
  fetchAuthorizedBlobUrl,
} from '../services/api'
import type {
  ContentItem,
  ExtractScenesResponse,
  GeneratedAudioItem,
  SceneSuggestion,
  StockVideoClipItem,
  StockVideoSearchResponse,
  VideoProjectItem,
  VideoStudioCapabilities,
} from '../types/api'
import { AudioNarrationPanel } from './AudioNarrationPanel'

interface VideoProducerStudioProps {
  initialContentId?: number | null
}

function formatBytes(bytes: number): string {
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)}\u00a0KB`
  return `${(bytes / (1024 * 1024)).toFixed(2)}\u00a0MB`
}

function composeScriptText(item: ContentItem): string {
  return [item.hook, item.body, item.cta]
    .map((p) => (p || '').trim())
    .filter(Boolean)
    .join('\n\n')
}

export function VideoProducerStudio({ initialContentId = null }: VideoProducerStudioProps) {
  const { showToast } = useToast()

  const [caps, setCaps] = useState<VideoStudioCapabilities | null>(null)
  const [scripts, setScripts] = useState<ContentItem[]>([])
  const [savedAudios, setSavedAudios] = useState<GeneratedAudioItem[]>([])
  const [projects, setProjects] = useState<VideoProjectItem[]>([])
  const [activeProject, setActiveProject] = useState<VideoProjectItem | null>(null)

  // Editable project draft state
  const [projectTitle, setProjectTitle] = useState('Untitled Narrated Video')
  const [selectedContentId, setSelectedContentId] = useState<number | null>(initialContentId)
  const [scriptText, setScriptText] = useState('')
  const [scriptLanguageHint, setScriptLanguageHint] = useState('')
  const [aspectRatio, setAspectRatio] = useState<'9:16' | '16:9' | '1:1'>('9:16')
  const [transitionStyle, setTransitionStyle] = useState<'crossfade' | 'none'>('crossfade')
  const [activeAudio, setActiveAudio] = useState<GeneratedAudioItem | null>(null)
  const [selectedClips, setSelectedClips] = useState<StockVideoClipItem[]>([])
  const [savingDraft, setSavingDraft] = useState(false)

  // Stock search & scenes
  const [scenes, setScenes] = useState<SceneSuggestion[]>([])
  const [extractingScenes, setExtractingScenes] = useState(false)
  const [searchQuery, setSearchQuery] = useState('')
  const [orientationFilter, setOrientationFilter] = useState<'all' | 'portrait' | 'landscape' | 'square'>('all')
  const [searchResults, setSearchResults] = useState<StockVideoClipItem[]>([])
  const [searchPage, setSearchPage] = useState(1)
  const [totalResults, setTotalResults] = useState(0)
  const [searching, setSearching] = useState(false)
  const [replacingIndex, setReplacingIndex] = useState<number | null>(null)
  const [previewClip, setPreviewClip] = useState<StockVideoClipItem | null>(null)

  // Rendering & final output player
  const [startingRender, setStartingRender] = useState(false)
  const [creditsOpen, setCreditsOpen] = useState(false)
  const [finalVideoUrl, setFinalVideoUrl] = useState<string | null>(null)
  const [loadingFinalPlayer, setLoadingFinalPlayer] = useState(false)
  const finalUrlRef = useRef<string | null>(null)
  const initializedFromQueryRef = useRef(false)

  const syncProjectIntoEditor = useCallback((proj: VideoProjectItem) => {
    setActiveProject(proj)
    setProjectTitle(proj.title)
    setSelectedContentId(proj.content_item_id)
    setScriptText(proj.script_text)
    setAspectRatio(proj.aspect_ratio)
    setTransitionStyle(proj.transition_style)
    setActiveAudio(proj.audio)
    setSelectedClips(proj.selected_clips || [])
  }, [])

  const loadWorkspace = useCallback(async () => {
    try {
      const [capRes, contentRes, audioRes, projRes] = await Promise.all([
        apiClient.get<VideoStudioCapabilities>('/video-studio/capabilities'),
        apiClient.get<ContentItem[]>('/content'),
        apiClient.get<GeneratedAudioItem[]>('/audio'),
        apiClient.get<VideoProjectItem[]>('/video-studio/projects'),
      ])
      setCaps(capRes.data)
      setScripts(contentRes.data)
      setSavedAudios(audioRes.data)
      setProjects(projRes.data)

      if (initialContentId && !initializedFromQueryRef.current) {
        initializedFromQueryRef.current = true
        const matchedScript = contentRes.data.find((s) => s.id === initialContentId)
        const existingProj = projRes.data.find((p) => p.content_item_id === initialContentId)
        if (existingProj) {
          syncProjectIntoEditor(existingProj)
          if (matchedScript) setScriptLanguageHint(matchedScript.language)
          return
        }
        if (matchedScript) {
          const text = composeScriptText(matchedScript)
          setSelectedContentId(matchedScript.id)
          setProjectTitle(`${matchedScript.title} (Video)`)
          setScriptText(text)
          setScriptLanguageHint(matchedScript.language)
          setAspectRatio(matchedScript.platform.toLowerCase() === 'youtube' ? '16:9' : '9:16')
          const linkedAudio = audioRes.data.find((a) => a.content_item_id === matchedScript.id) || null
          setActiveAudio(linkedAudio)
          return
        }
      }

      if (projRes.data.length > 0 && !activeProject) {
        syncProjectIntoEditor(projRes.data[0])
      }
    } catch (err) {
      showToast(extractApiError(err, 'Failed to load AI Video Producer'), 'error')
    }
  }, [initialContentId, showToast, syncProjectIntoEditor, activeProject])

  useEffect(() => {
    void loadWorkspace()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [initialContentId])

  // Poll project status while queued/downloading/rendering
  const activeStatus = activeProject?.status
  const activeProjectId = activeProject?.id

  useEffect(() => {
    if (!activeProjectId) return
    if (activeStatus !== 'queued' && activeStatus !== 'downloading_clips' && activeStatus !== 'rendering') {
      return
    }
    const timer = window.setInterval(async () => {
      try {
        const res = await apiClient.get<VideoProjectItem>(`/video-studio/projects/${activeProjectId}`)
        setActiveProject(res.data)
        setProjects((prev) => prev.map((p) => (p.id === res.data.id ? res.data : p)))
        if (res.data.status === 'completed') {
          showToast('Final narrated video assembled and ready!', 'success')
        } else if (res.data.status === 'failed') {
          showToast(res.data.error_message || 'Video assembly failed.', 'error')
        }
      } catch {
        // Ignore transient poll errors
      }
    }, 1200)
    return () => window.clearInterval(timer)
  }, [activeProjectId, activeStatus, showToast])

  // Load final assembled video blob URL when output_ready becomes true
  useEffect(() => {
    let cancelled = false
    async function loadFinalBlob() {
      if (finalUrlRef.current) {
        URL.revokeObjectURL(finalUrlRef.current)
        finalUrlRef.current = null
      }
      setFinalVideoUrl(null)
      if (!activeProject?.output_ready) return

      setLoadingFinalPlayer(true)
      try {
        const url = await fetchAuthorizedBlobUrl(`/video-studio/projects/${activeProject.id}/file`)
        if (cancelled) {
          URL.revokeObjectURL(url)
          return
        }
        finalUrlRef.current = url
        setFinalVideoUrl(url)
      } catch (err) {
        if (!cancelled) {
          showToast(extractApiError(err, 'Unable to load final video preview'), 'error')
        }
      } finally {
        if (!cancelled) setLoadingFinalPlayer(false)
      }
    }
    void loadFinalBlob()
    return () => {
      cancelled = true
      if (finalUrlRef.current) {
        URL.revokeObjectURL(finalUrlRef.current)
        finalUrlRef.current = null
      }
    }
  }, [activeProject?.id, activeProject?.output_ready, activeProject?.updated_at, showToast])

  const persistProject = async (overrides?: {
    audioId?: number | null
    clips?: StockVideoClipItem[]
    title?: string
    script?: string
    contentId?: number | null
  }): Promise<VideoProjectItem | null> => {
    const nextAudioId = overrides && 'audioId' in overrides ? overrides.audioId : activeAudio?.id ?? null
    const nextClips = overrides?.clips ?? selectedClips
    const nextTitle = (overrides?.title ?? projectTitle).trim() || 'Untitled Narrated Video'
    const nextScript = overrides?.script ?? scriptText
    const nextContentId =
      overrides && 'contentId' in overrides ? overrides.contentId : selectedContentId

    setSavingDraft(true)
    try {
      let resData: VideoProjectItem
      if (activeProject) {
        const res = await apiClient.patch<VideoProjectItem>(`/video-studio/projects/${activeProject.id}`, {
          title: nextTitle,
          content_item_id: nextContentId,
          audio_id: nextAudioId,
          clear_audio: nextAudioId === null,
          script_text: nextScript,
          aspect_ratio: aspectRatio,
          transition_style: transitionStyle,
          selected_clips: nextClips,
        })
        resData = res.data
        setProjects((prev) => prev.map((p) => (p.id === resData.id ? resData : p)))
      } else {
        const res = await apiClient.post<VideoProjectItem>('/video-studio/projects', {
          title: nextTitle,
          content_item_id: nextContentId,
          audio_id: nextAudioId,
          script_text: nextScript,
          aspect_ratio: aspectRatio,
          transition_style: transitionStyle,
          selected_clips: nextClips,
        })
        resData = res.data
        setProjects((prev) => [resData, ...prev])
      }
      setActiveProject(resData)
      return resData
    } catch (err) {
      showToast(extractApiError(err, 'Could not save video project'), 'error')
      return null
    } finally {
      setSavingDraft(false)
    }
  }

  const handleLoadScript = (contentIdStr: string) => {
    if (!contentIdStr) {
      setSelectedContentId(null)
      setScriptLanguageHint('')
      return
    }
    const id = Number(contentIdStr)
    const found = scripts.find((s) => s.id === id)
    if (!found) return
    const composed = composeScriptText(found)
    setSelectedContentId(found.id)
    setScriptText(composed)
    setScriptLanguageHint(found.language)
    if (!activeProject || projectTitle === 'Untitled Narrated Video') {
      setProjectTitle(`${found.title} (Video)`)
    }
    const matchingAudio = savedAudios.find((a) => a.content_item_id === found.id)
    if (matchingAudio) {
      setActiveAudio(matchingAudio)
    }
    showToast(`Loaded script "${found.title}"`, 'info')
  }

  const handleNewProject = () => {
    setActiveProject(null)
    setProjectTitle('New Narrated Video')
    setSelectedContentId(null)
    setScriptText('')
    setScriptLanguageHint('')
    setActiveAudio(null)
    setSelectedClips([])
    setScenes([])
    setReplacingIndex(null)
  }

  const handleAudioReady = async (audio: GeneratedAudioItem) => {
    setActiveAudio(audio)
    setSavedAudios((prev) => {
      const exists = prev.some((a) => a.id === audio.id)
      return exists ? prev.map((a) => (a.id === audio.id ? audio : a)) : [audio, ...prev]
    })
    await persistProject({ audioId: audio.id })
  }

  const handleExtractScenes = async () => {
    if (!scriptText.trim() && !selectedContentId) {
      showToast('Enter or load a script first to suggest visual scenes.', 'error')
      return
    }
    setExtractingScenes(true)
    try {
      const res = await apiClient.post<ExtractScenesResponse>('/stock-videos/extract-scenes', {
        content_item_id: !scriptText.trim() ? selectedContentId : undefined,
        script_text: scriptText.trim() || undefined,
        max_scenes: 5,
        use_ai: true,
      })
      setScenes(res.data.scenes)
      if (res.data.scenes.length > 0 && !searchQuery.trim()) {
        setSearchQuery(res.data.scenes[0].search_query)
      }
      showToast(`Extracted ${res.data.scenes.length} scene search queries.`, 'success')
    } catch (err) {
      showToast(extractApiError(err, 'Failed to extract scenes from script'), 'error')
    } finally {
      setExtractingScenes(false)
    }
  }

  const executeSearch = async (queryText: string, pageNum = 1) => {
    const q = queryText.trim()
    if (!q) {
      showToast('Enter search keywords for stock footage.', 'error')
      return
    }
    setSearching(true)
    setSearchQuery(q)
    try {
      const res = await apiClient.get<StockVideoSearchResponse>('/stock-videos/search', {
        params: {
          query: q,
          orientation: orientationFilter === 'all' ? undefined : orientationFilter,
          page: pageNum,
          per_page: 9,
        },
      })
      setSearchResults(res.data.results)
      setSearchPage(res.data.page)
      setTotalResults(res.data.total_results)
    } catch (err) {
      showToast(extractApiError(err, 'Stock video search failed'), 'error')
    } finally {
      setSearching(false)
    }
  }

  const handleSelectOrReplaceClip = async (clip: StockVideoClipItem, sceneLabel = '') => {
    const itemToStore = sceneLabel ? { ...clip, scene_label: sceneLabel } : clip
    let updated: StockVideoClipItem[]

    if (replacingIndex !== null && replacingIndex >= 0 && replacingIndex < selectedClips.length) {
      updated = selectedClips.map((c, idx) => (idx === replacingIndex ? itemToStore : c))
      setReplacingIndex(null)
      showToast(`Replaced clip #${replacingIndex + 1} with "${clip.title}".`, 'success')
    } else {
      const alreadyIdx = selectedClips.findIndex((c) => c.external_id === clip.external_id)
      if (alreadyIdx >= 0) {
        updated = selectedClips.filter((_, idx) => idx !== alreadyIdx)
        showToast(`Removed "${clip.title}" from selection.`, 'info')
      } else {
        updated = [...selectedClips, itemToStore]
        showToast(`Added "${clip.title}" (${clip.duration}s).`, 'success')
      }
    }
    setSelectedClips(updated)
    if (activeProject) {
      await persistProject({ clips: updated })
    }
  }

  const handleMoveClip = async (index: number, direction: -1 | 1) => {
    const targetIdx = index + direction
    if (targetIdx < 0 || targetIdx >= selectedClips.length) return
    const copy = [...selectedClips]
    const [moved] = copy.splice(index, 1)
    copy.splice(targetIdx, 0, moved)
    setSelectedClips(copy)
    if (activeProject) {
      await persistProject({ clips: copy })
    }
  }

  const handleRemoveClip = async (index: number) => {
    const updated = selectedClips.filter((_, idx) => idx !== index)
    if (replacingIndex === index) setReplacingIndex(null)
    setSelectedClips(updated)
    if (activeProject) {
      await persistProject({ clips: updated })
    }
  }

  const handleAssembleVideo = async () => {
    if (!activeAudio) {
      showToast('Generate or select an Edge TTS narration track first.', 'error')
      return
    }
    if (selectedClips.length === 0) {
      showToast('Select at least one stock video clip first.', 'error')
      return
    }
    setStartingRender(true)
    try {
      const saved = await persistProject({ audioId: activeAudio.id, clips: selectedClips })
      if (!saved) return
      const res = await apiClient.post<VideoProjectItem>(`/video-studio/projects/${saved.id}/render`)
      setActiveProject(res.data)
      setProjects((prev) => prev.map((p) => (p.id === res.data.id ? res.data : p)))
      showToast('Video assembly started in background…', 'info')
    } catch (err) {
      showToast(extractApiError(err, 'Could not start video assembly'), 'error')
    } finally {
      setStartingRender(false)
    }
  }

  const handleDownloadFinalVideo = async () => {
    if (!activeProject) return
    try {
      const safeName = `${(activeProject.title || 'creatoros_video').replace(/[^A-Za-z0-9_-]+/g, '_').slice(0, 48)}.mp4`
      await downloadAuthorizedFile(`/video-studio/projects/${activeProject.id}/file?download=true`, safeName)
    } catch (err) {
      showToast(extractApiError(err, 'Failed to download final video'), 'error')
    }
  }

  const totalClipsDuration = useMemo(
    () => selectedClips.reduce((acc, c) => acc + (Number(c.duration) || 0), 0),
    [selectedClips]
  )

  const videoCredits = useMemo(() => {
    if (!activeProject) return []
    const defaultUrl =
      caps?.attribution_url ||
      'https://coverr.co/?utm_source=creatoros_ai&utm_medium=referral&utm_campaign=api'
    const seen = new Set<string>()
    const items: Array<{
      key: string
      label: string
      title: string
      attribution: string
      href: string
    }> = []

    for (const clip of activeProject.selected_clips || []) {
      const dedupeKey = `${clip.provider}:${clip.external_id || clip.source_url}`
      if (seen.has(dedupeKey)) continue
      seen.add(dedupeKey)

      const providerName = clip.provider
        ? `${clip.provider.charAt(0).toUpperCase()}${clip.provider.slice(1)}`
        : 'Coverr'
      const rawUrl = (clip.source_url || clip.author_url || defaultUrl).trim()
      const safeHref =
        rawUrl.startsWith('https://') || rawUrl.startsWith('http://') ? rawUrl : defaultUrl
      items.push({
        key: dedupeKey,
        label: `${providerName} Video ${items.length + 1}`,
        title: clip.title || '',
        attribution: clip.attribution_text || 'Videos by Coverr',
        href: safeHref,
      })
    }

    if (items.length === 0 && activeProject.attribution_summary) {
      const urls = activeProject.attribution_summary.match(/https?:\/\/[^\s)]+/g) || []
      const uniqUrls = Array.from(new Set(urls))
      uniqUrls.forEach((url, idx) => {
        items.push({
          key: `summary-${idx}`,
          label: `Coverr Video ${idx + 1}`,
          title: '',
          attribution: caps?.attribution_credit || 'Videos by Coverr',
          href: url,
        })
      })
    }

    return items
  }, [activeProject, caps?.attribution_credit, caps?.attribution_url])

  const isRendering =
    activeProject?.status === 'queued' ||
    activeProject?.status === 'downloading_clips' ||
    activeProject?.status === 'rendering'

  return (
    <div className="space-y-6">
      {/* Capabilities Banner */}
      {caps && (
        <div className="flex flex-wrap items-center gap-2 rounded-2xl border border-slate-800/80 bg-slate-900/50 px-4 py-2.5 text-xs text-slate-300">
          <AlertCircle className="h-4 w-4 shrink-0 text-indigo-400" aria-hidden="true" />
          <span>
            Edge TTS: <strong className="text-emerald-300">{caps.edge_tts_available ? 'Ready' : 'Unavailable'}</strong>
          </span>
          <span aria-hidden="true">·</span>
          <span>
            Stock Video (Coverr):{' '}
            <strong className={caps.coverr_configured ? 'text-emerald-300' : 'text-amber-300'}>
              {caps.coverr_configured ? 'Connected' : 'API key required (COVERR_API_KEY)'}
            </strong>
          </span>
          <span aria-hidden="true">·</span>
          <span>
            FFmpeg Assembly:{' '}
            <strong className={caps.ffmpeg_available ? 'text-emerald-300' : 'text-rose-300'}>
              {caps.ffmpeg_available ? 'Ready' : 'FFmpeg not found'}
            </strong>
          </span>
        </div>
      )}

      {/* Project Configuration Bar */}
      <section className="glass-panel space-y-4 rounded-3xl p-5 sm:p-6">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="text-base font-bold text-white">Video Production Project</h2>
            <p className="text-xs text-slate-400">
              Combine your script narration with Coverr stock clips into a synchronized final MP4.
            </p>
          </div>
          <div className="flex flex-wrap items-center gap-2">
            <button
              type="button"
              onClick={handleNewProject}
              className="inline-flex items-center gap-1.5 rounded-xl border border-slate-700 bg-slate-900 px-3 py-1.5 text-xs font-semibold text-slate-200 hover:bg-slate-800"
            >
              <Plus className="h-3.5 w-3.5" aria-hidden="true" />
              New Project
            </button>
            <button
              type="button"
              disabled={savingDraft || isRendering}
              onClick={() => void persistProject()}
              className="inline-flex items-center gap-1.5 rounded-xl border border-indigo-500/40 bg-indigo-500/15 px-3 py-1.5 text-xs font-semibold text-indigo-100 hover:bg-indigo-500/25 disabled:opacity-60"
            >
              {savingDraft ? <Loader2 className="h-3.5 w-3.5 animate-spin" aria-hidden="true" /> : null}
              {activeProject ? 'Save Project' : 'Create Project Draft'}
            </button>
          </div>
        </div>

        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          <div>
            <label htmlFor="vp-project-select" className="mb-1 block text-[11px] font-medium text-slate-300">
              Saved Projects ({projects.length})
            </label>
            <select
              id="vp-project-select"
              value={activeProject?.id ?? ''}
              onChange={(e) => {
                const found = projects.find((p) => p.id === Number(e.target.value))
                if (found) syncProjectIntoEditor(found)
              }}
              className="w-full rounded-xl border border-slate-700 bg-slate-950/75 px-3 py-2 text-xs text-white"
            >
              <option value="">— Current New Draft —</option>
              {projects.map((p) => (
                <option key={p.id} value={p.id}>
                  #{p.id} · {p.title} ({p.status})
                </option>
              ))}
            </select>
          </div>

          <div>
            <label htmlFor="vp-title" className="mb-1 block text-[11px] font-medium text-slate-300">
              Project Title
            </label>
            <input
              id="vp-title"
              type="text"
              value={projectTitle}
              onChange={(e) => setProjectTitle(e.target.value)}
              className="w-full rounded-xl border border-slate-700 bg-slate-950/75 px-3 py-2 text-xs text-white"
            />
          </div>

          <div>
            <label htmlFor="vp-aspect" className="mb-1 block text-[11px] font-medium text-slate-300">
              Output Aspect Ratio
            </label>
            <select
              id="vp-aspect"
              value={aspectRatio}
              onChange={(e) => setAspectRatio(e.target.value as '9:16' | '16:9' | '1:1')}
              className="w-full rounded-xl border border-slate-700 bg-slate-950/75 px-3 py-2 text-xs text-white"
            >
              <option value="9:16">9:16 Vertical (Reels / Shorts)</option>
              <option value="16:9">16:9 Landscape (YouTube)</option>
              <option value="1:1">1:1 Square (Feed)</option>
            </select>
          </div>

          <div>
            <label htmlFor="vp-transition" className="mb-1 block text-[11px] font-medium text-slate-300">
              Clip Transition
            </label>
            <select
              id="vp-transition"
              value={transitionStyle}
              onChange={(e) => setTransitionStyle(e.target.value as 'crossfade' | 'none')}
              className="w-full rounded-xl border border-slate-700 bg-slate-950/75 px-3 py-2 text-xs text-white"
            >
              <option value="crossfade">Smooth Crossfade (0.5s)</option>
              <option value="none">Hard Cut</option>
            </select>
          </div>
        </div>

        <div>
          <label htmlFor="vp-script-source" className="mb-1 block text-[11px] font-medium text-slate-300">
            Load Script from AI Content Studio / Library (optional)
          </label>
          <select
            id="vp-script-source"
            value={selectedContentId ?? ''}
            onChange={(e) => handleLoadScript(e.target.value)}
            className="w-full rounded-xl border border-slate-700 bg-slate-950/75 px-3 py-2 text-xs text-white"
          >
            <option value="">— Enter custom script below or choose a saved script —</option>
            {scripts.map((s) => (
              <option key={s.id} value={s.id}>
                {s.title} ({s.platform} · {s.language})
              </option>
            ))}
          </select>
        </div>
      </section>

      {/* Step 1 & 2: Narration Script + Edge TTS */}
      <section className="glass-panel rounded-3xl p-5 sm:p-6">
        <AudioNarrationPanel
          contentItemId={selectedContentId}
          initialTitle={projectTitle}
          initialText={scriptText}
          preferredLanguageHint={scriptLanguageHint}
          activeAudio={activeAudio}
          savedAudios={savedAudios}
          onAudioReady={(a) => void handleAudioReady(a)}
          onSelectSavedAudio={(a) => {
            setActiveAudio(a)
            void persistProject({ audioId: a.id })
          }}
          onTextChange={(txt) => setScriptText(txt)}
        />
      </section>

      {/* Step 3: Stock Footage Search (Coverr) */}
      <section className="glass-panel space-y-4 rounded-3xl p-5 sm:p-6">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h3 className="flex items-center gap-2 text-base font-semibold text-white">
              <Film className="h-4 w-4 text-blue-400" aria-hidden="true" />
              Stock Footage Search (Coverr)
            </h3>
            <p className="text-xs text-slate-400">
              Search by keywords or extract visual scene queries from your script.{' '}
              <a
                href={
                  caps?.attribution_url ||
                  'https://coverr.co/?utm_source=creatoros_ai&utm_medium=referral&utm_campaign=api'
                }
                target="_blank"
                rel="noopener noreferrer"
                className="text-indigo-300 hover:underline"
              >
                {caps?.attribution_credit || 'Videos by Coverr'}
              </a>
            </p>
          </div>
          <button
            type="button"
            onClick={() => void handleExtractScenes()}
            disabled={extractingScenes}
            className="inline-flex items-center gap-1.5 rounded-xl border border-indigo-500/40 bg-indigo-500/15 px-3.5 py-2 text-xs font-semibold text-indigo-100 hover:bg-indigo-500/25 disabled:opacity-60"
          >
            {extractingScenes ? (
              <Loader2 className="h-3.5 w-3.5 animate-spin" aria-hidden="true" />
            ) : (
              <Sparkles className="h-3.5 w-3.5 text-amber-300" aria-hidden="true" />
            )}
            {extractingScenes ? 'Extracting Scenes…' : 'Suggest Scenes from Script'}
          </button>
        </div>

        {scenes.length > 0 && (
          <div className="space-y-2">
            <div className="text-[11px] font-medium text-indigo-300">
              Click a script scene to search matching stock footage:
            </div>
            <div className="flex flex-wrap gap-2">
              {scenes.map((sc) => (
                <button
                  key={sc.scene_number}
                  type="button"
                  onClick={() => void executeSearch(sc.search_query, 1)}
                  className="rounded-xl border border-slate-700 bg-slate-900/70 px-3 py-1.5 text-left text-xs text-slate-200 transition-colors hover:border-indigo-500/60 hover:bg-indigo-500/15"
                >
                  <span className="font-semibold text-indigo-300">Scene {sc.scene_number}:</span>{' '}
                  {sc.search_query}
                </button>
              ))}
            </div>
          </div>
        )}

        <form
          onSubmit={(e) => {
            e.preventDefault()
            void executeSearch(searchQuery, 1)
          }}
          className="grid gap-3 sm:grid-cols-4"
        >
          <div className="relative sm:col-span-2">
            <Search className="pointer-events-none absolute left-3 top-2.5 h-4 w-4 text-slate-400" aria-hidden="true" />
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Search Coverr stock video (e.g. college student laptop, coding workspace)…"
              aria-label="Stock video search query"
              className="w-full rounded-xl border border-slate-700 bg-slate-950/75 py-2 pl-9 pr-3 text-xs text-white placeholder:text-slate-500"
            />
          </div>
          <select
            value={orientationFilter}
            onChange={(e) =>
              setOrientationFilter(e.target.value as 'all' | 'portrait' | 'landscape' | 'square')
            }
            aria-label="Filter stock footage orientation"
            className="rounded-xl border border-slate-700 bg-slate-950/75 px-3 py-2 text-xs text-white"
          >
            <option value="all">All Orientations</option>
            <option value="portrait">Portrait (9:16)</option>
            <option value="landscape">Landscape (16:9)</option>
            <option value="square">Square (1:1)</option>
          </select>
          <button
            type="submit"
            disabled={searching}
            className="inline-flex items-center justify-center gap-1.5 rounded-xl bg-blue-600 px-4 py-2 text-xs font-semibold text-white hover:bg-blue-500 disabled:opacity-60"
          >
            {searching ? <Loader2 className="h-3.5 w-3.5 animate-spin" aria-hidden="true" /> : <Search className="h-3.5 w-3.5" aria-hidden="true" />}
            {searching ? 'Searching…' : 'Search Footage'}
          </button>
        </form>

        {replacingIndex !== null && (
          <div className="flex items-center justify-between gap-2 rounded-xl border border-amber-500/40 bg-amber-500/10 px-3.5 py-2 text-xs text-amber-200">
            <span>
              Replacing selected clip #{replacingIndex + 1} — select any video card below to swap it.
            </span>
            <button
              type="button"
              onClick={() => setReplacingIndex(null)}
              className="rounded-lg border border-amber-500/40 px-2 py-0.5 text-[11px] font-semibold hover:bg-amber-500/20"
            >
              Cancel
            </button>
          </div>
        )}

        {searchResults.length > 0 ? (
          <div className="space-y-4">
            <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
              {searchResults.map((clip) => {
                const isSelected = selectedClips.some((c) => c.external_id === clip.external_id)
                return (
                  <article
                    key={clip.external_id}
                    className={`glass-panel-subtle flex flex-col justify-between overflow-hidden rounded-2xl border transition-colors ${
                      isSelected ? 'border-emerald-500/60' : 'border-slate-800'
                    }`}
                  >
                    <div>
                      <div className="relative aspect-video w-full overflow-hidden bg-slate-950">
                        <img
                          src={clip.thumbnail_url}
                          alt={clip.title}
                          loading="lazy"
                          className="h-full w-full object-cover"
                        />
                        <span className="absolute bottom-2 right-2 rounded-md bg-slate-950/85 px-2 py-0.5 font-mono text-[10px] font-semibold text-white tabular-nums">
                          {clip.duration}s · {clip.aspect_ratio}
                        </span>
                        <span className="absolute left-2 top-2 rounded-md bg-slate-950/80 px-2 py-0.5 text-[10px] font-medium capitalize text-blue-300">
                          {clip.provider}
                        </span>
                      </div>

                      <div className="space-y-1.5 p-3.5 text-xs">
                        <div className="truncate font-semibold text-white" title={clip.title}>
                          {clip.title}
                        </div>
                        <div className="flex flex-wrap items-center gap-2 text-[11px] text-slate-400 tabular-nums">
                          <span>
                            {clip.width}×{clip.height}
                          </span>
                          <span>·</span>
                          <a
                            href={clip.author_url || clip.source_url}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="inline-flex items-center gap-1 text-indigo-300 hover:underline"
                          >
                            {clip.author_name}
                            <ExternalLink className="h-3 w-3" aria-hidden="true" />
                          </a>
                        </div>
                        {clip.available_resolutions && clip.available_resolutions.length > 0 && (
                          <div className="flex flex-wrap gap-1 pt-0.5">
                            {clip.available_resolutions.map((resLabel) => (
                              <span
                                key={resLabel}
                                className="rounded bg-slate-800/90 px-1.5 py-0.5 text-[10px] text-slate-300 tabular-nums"
                              >
                                {resLabel}
                              </span>
                            ))}
                          </div>
                        )}
                      </div>
                    </div>

                    <div className="flex items-center gap-2 border-t border-slate-800/80 p-3">
                      <button
                        type="button"
                        onClick={() => setPreviewClip(clip)}
                        className="inline-flex flex-1 items-center justify-center gap-1 rounded-xl border border-slate-700 bg-slate-900 px-2.5 py-1.5 text-[11px] font-semibold text-slate-200 hover:bg-slate-800"
                      >
                        <Play className="h-3 w-3" aria-hidden="true" />
                        Preview
                      </button>
                      <button
                        type="button"
                        onClick={() => void handleSelectOrReplaceClip(clip)}
                        className={`inline-flex flex-1 items-center justify-center gap-1 rounded-xl px-2.5 py-1.5 text-[11px] font-semibold transition-colors ${
                          replacingIndex !== null
                            ? 'bg-amber-600 text-white hover:bg-amber-500'
                            : isSelected
                              ? 'border border-emerald-500/40 bg-emerald-500/20 text-emerald-200 hover:bg-emerald-500/30'
                              : 'bg-indigo-600 text-white hover:bg-indigo-500'
                        }`}
                      >
                        {replacingIndex !== null ? (
                          <>
                            <RefreshCw className="h-3 w-3" aria-hidden="true" />
                            Use Here
                          </>
                        ) : isSelected ? (
                          <>
                            <Check className="h-3 w-3" aria-hidden="true" />
                            Selected
                          </>
                        ) : (
                          <>
                            <Plus className="h-3 w-3" aria-hidden="true" />
                            Select Clip
                          </>
                        )}
                      </button>
                    </div>
                  </article>
                )
              })}
            </div>

            {totalResults > 9 && (
              <div className="flex items-center justify-between text-xs text-slate-400">
                <span className="tabular-nums">
                  Page {searchPage} · {totalResults.toLocaleString()} results on Coverr
                </span>
                <div className="flex gap-2">
                  <button
                    type="button"
                    disabled={searchPage <= 1 || searching}
                    onClick={() => void executeSearch(searchQuery, searchPage - 1)}
                    className="rounded-lg border border-slate-700 px-3 py-1 hover:bg-slate-800 disabled:opacity-50"
                  >
                    Previous
                  </button>
                  <button
                    type="button"
                    disabled={searchPage * 9 >= totalResults || searching}
                    onClick={() => void executeSearch(searchQuery, searchPage + 1)}
                    className="rounded-lg border border-slate-700 px-3 py-1 hover:bg-slate-800 disabled:opacity-50"
                  >
                    Next
                  </button>
                </div>
              </div>
            )}
          </div>
        ) : (
          <div className="rounded-2xl border border-dashed border-slate-800 p-6 text-center text-xs text-slate-400">
            {caps && !caps.coverr_configured
              ? 'Add COVERR_API_KEY in .env on the backend to search and preview live Coverr stock videos.'
              : 'Search keywords above or click “Suggest Scenes from Script” to find stock video footage.'}
          </div>
        )}
      </section>

      {/* Step 4: Selected Clips Overview + Assemble Final Video */}
      <section className="glass-panel space-y-5 rounded-3xl p-5 sm:p-6">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h3 className="flex items-center gap-2 text-base font-semibold text-white">
              <Layers className="h-4 w-4 text-emerald-400" aria-hidden="true" />
              Selected Clips &amp; Final Video Assembly ({selectedClips.length})
            </h3>
            <p className="text-xs text-slate-400 tabular-nums">
              {activeAudio
                ? `Narration: ${activeAudio.duration_seconds.toFixed(1)}s`
                : 'No narration attached yet'}{' '}
              · Selected footage: {totalClipsDuration.toFixed(1)}s
              {activeAudio && selectedClips.length > 0
                ? totalClipsDuration >= activeAudio.duration_seconds
                  ? ' — clips will be trimmed & balanced across the narration.'
                  : ' — clips will loop smoothly to cover the full narration.'
                : ''}
            </p>
          </div>

          <button
            type="button"
            disabled={
              startingRender ||
              isRendering ||
              !activeAudio ||
              selectedClips.length === 0 ||
              (caps !== null && !caps.ffmpeg_available)
            }
            onClick={() => void handleAssembleVideo()}
            className="inline-flex items-center gap-2 rounded-xl bg-gradient-to-r from-emerald-600 to-indigo-600 px-5 py-2.5 text-xs font-semibold text-white shadow-lg shadow-emerald-600/20 hover:opacity-95 disabled:opacity-50"
          >
            {startingRender || isRendering ? (
              <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
            ) : (
              <Video className="h-4 w-4" aria-hidden="true" />
            )}
            {isRendering ? 'Assembling Video…' : 'Generate Final Video'}
          </button>
        </div>

        {selectedClips.length === 0 ? (
          <div className="rounded-2xl border border-dashed border-slate-800 p-6 text-center text-xs text-slate-400">
            Select one or more stock clips from the search results above to include them in your timeline.
          </div>
        ) : (
          <div className="grid gap-3 md:grid-cols-2 lg:grid-cols-3">
            {selectedClips.map((clip, idx) => (
              <div
                key={`${clip.external_id}-${idx}`}
                className={`glass-panel-subtle flex items-center gap-3 rounded-2xl p-3 text-xs ${
                  replacingIndex === idx ? 'border-amber-500/70' : ''
                }`}
              >
                <img
                  src={clip.thumbnail_url}
                  alt={clip.title}
                  className="h-16 w-24 shrink-0 rounded-lg bg-slate-950 object-cover"
                />
                <div className="min-w-0 flex-1 space-y-1">
                  <div className="truncate font-semibold text-white">
                    #{idx + 1} · {clip.title}
                  </div>
                  <div className="text-[11px] text-slate-400 tabular-nums">
                    {clip.duration}s · {clip.width}×{clip.height}
                  </div>
                  <div className="truncate text-[10px] text-indigo-300">{clip.attribution_text}</div>
                  <div className="flex flex-wrap items-center gap-1 pt-0.5">
                    <button
                      type="button"
                      onClick={() => void handleMoveClip(idx, -1)}
                      disabled={idx === 0}
                      aria-label={`Move clip ${idx + 1} earlier`}
                      className="rounded border border-slate-700 p-1 text-slate-300 hover:bg-slate-800 disabled:opacity-40"
                    >
                      <ArrowUp className="h-3 w-3" aria-hidden="true" />
                    </button>
                    <button
                      type="button"
                      onClick={() => void handleMoveClip(idx, 1)}
                      disabled={idx === selectedClips.length - 1}
                      aria-label={`Move clip ${idx + 1} later`}
                      className="rounded border border-slate-700 p-1 text-slate-300 hover:bg-slate-800 disabled:opacity-40"
                    >
                      <ArrowDown className="h-3 w-3" aria-hidden="true" />
                    </button>
                    <button
                      type="button"
                      onClick={() => setReplacingIndex(idx)}
                      className="rounded border border-amber-500/40 bg-amber-500/10 px-2 py-0.5 text-[10px] font-medium text-amber-200 hover:bg-amber-500/20"
                    >
                      Replace
                    </button>
                    <button
                      type="button"
                      onClick={() => void handleRemoveClip(idx)}
                      aria-label={`Remove clip ${idx + 1}`}
                      className="rounded border border-rose-500/35 p-1 text-rose-300 hover:bg-rose-500/15"
                    >
                      <Trash2 className="h-3 w-3" aria-hidden="true" />
                    </button>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}

        {/* Progress & Error State */}
        {activeProject && (isRendering || activeProject.status === 'failed') && (
          <div
            aria-live="polite"
            className={`space-y-2 rounded-2xl border p-4 text-xs ${
              activeProject.status === 'failed'
                ? 'border-rose-500/40 bg-rose-500/10 text-rose-200'
                : 'border-indigo-500/35 bg-indigo-950/35 text-indigo-100'
            }`}
          >
            <div className="flex items-center justify-between font-semibold">
              <span className="capitalize">Status: {activeProject.status.replace('_', ' ')}</span>
              <span className="font-mono tabular-nums">{activeProject.progress_percent}%</span>
            </div>
            {isRendering && (
              <div className="h-2 w-full overflow-hidden rounded-full bg-slate-800">
                <div
                  className="h-full bg-gradient-to-r from-indigo-500 to-emerald-400 transition-all duration-300"
                  style={{ width: `${Math.max(5, activeProject.progress_percent)}%` }}
                />
              </div>
            )}
            <p>{activeProject.error_message || activeProject.progress_message}</p>
          </div>
        )}

        {/* Final Video Preview & Download */}
        {activeProject?.output_ready && (
          <div className="space-y-4 rounded-2xl border border-emerald-500/35 bg-slate-950/80 p-4 sm:p-5">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <h4 className="text-sm font-bold text-emerald-300">Final Assembled Video Ready</h4>
                <p className="text-xs text-slate-400 tabular-nums">
                  {activeProject.aspect_ratio} · {activeProject.output_duration_seconds.toFixed(1)}s ·{' '}
                  {formatBytes(activeProject.output_size_bytes)}
                </p>
              </div>
              <button
                type="button"
                onClick={() => void handleDownloadFinalVideo()}
                className="inline-flex items-center gap-1.5 rounded-xl bg-emerald-600 px-4 py-2 text-xs font-semibold text-white hover:bg-emerald-500"
              >
                <Download className="h-3.5 w-3.5" aria-hidden="true" />
                Download Final MP4
              </button>
            </div>

            {loadingFinalPlayer ? (
              <div className="flex items-center gap-2 py-8 text-xs text-slate-400">
                <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
                Loading final video preview…
              </div>
            ) : finalVideoUrl ? (
              <video
                controls
                src={finalVideoUrl}
                className="mx-auto max-h-[460px] w-full rounded-xl bg-black"
              />
            ) : null}

            <div className="rounded-xl border border-slate-800/90 bg-slate-900/70 text-[11px] text-slate-300">
              <div className="flex flex-wrap items-center justify-between gap-2 px-3.5 py-2.5">
                <button
                  type="button"
                  aria-expanded={creditsOpen}
                  aria-controls="final-video-credits-list"
                  onClick={() => setCreditsOpen((prev) => !prev)}
                  className="inline-flex items-center gap-2 font-semibold text-indigo-200 transition-colors hover:text-white focus-visible:ring-2 focus-visible:ring-indigo-400"
                >
                  <span>Video Credits</span>
                  {videoCredits.length > 0 && (
                    <span className="rounded-full bg-slate-800 px-2 py-0.5 text-[10px] font-medium text-slate-300 tabular-nums">
                      {videoCredits.length} {videoCredits.length === 1 ? 'source' : 'sources'}
                    </span>
                  )}
                  {creditsOpen ? (
                    <ChevronUp className="h-3.5 w-3.5 text-slate-400" aria-hidden="true" />
                  ) : (
                    <ChevronDown className="h-3.5 w-3.5 text-slate-400" aria-hidden="true" />
                  )}
                </button>
                <a
                  href={
                    caps?.attribution_url ||
                    'https://coverr.co/?utm_source=creatoros_ai&utm_medium=referral&utm_campaign=api'
                  }
                  target="_blank"
                  rel="noopener noreferrer"
                  className="inline-flex items-center gap-1 font-medium text-indigo-300 hover:underline"
                >
                  {caps?.attribution_credit || 'Videos by Coverr'}
                  <ExternalLink className="h-3 w-3" aria-hidden="true" />
                </a>
              </div>

              {creditsOpen && (
                <div
                  id="final-video-credits-list"
                  className="border-t border-slate-800/80 px-3.5 py-2.5"
                >
                  {videoCredits.length === 0 ? (
                    <p className="text-slate-400">
                      Licensed stock footage provided by{' '}
                      <a
                        href={
                          caps?.attribution_url ||
                          'https://coverr.co/?utm_source=creatoros_ai&utm_medium=referral&utm_campaign=api'
                        }
                        target="_blank"
                        rel="noopener noreferrer"
                        className="text-indigo-300 hover:underline"
                      >
                        {caps?.attribution_credit || 'Videos by Coverr'}
                      </a>
                      .
                    </p>
                  ) : (
                    <ul className="space-y-1.5">
                      {videoCredits.map((credit) => (
                        <li
                          key={credit.key}
                          className="flex flex-wrap items-center justify-between gap-2 rounded-lg bg-slate-950/60 px-2.5 py-1.5"
                        >
                          <div className="flex min-w-0 items-center gap-2">
                            <a
                              href={credit.href}
                              target="_blank"
                              rel="noopener noreferrer"
                              className="inline-flex shrink-0 items-center gap-1 font-semibold text-indigo-300 hover:underline"
                            >
                              {credit.label}
                              <ExternalLink className="h-3 w-3" aria-hidden="true" />
                            </a>
                            {credit.title && (
                              <span className="truncate text-slate-400" title={credit.title}>
                                · {credit.title}
                              </span>
                            )}
                          </div>
                          <span className="shrink-0 text-[10px] text-slate-400">
                            {credit.attribution}
                          </span>
                        </li>
                      ))}
                    </ul>
                  )}
                </div>
              )}
            </div>
          </div>
        )}
      </section>

      {/* Stock Video Preview Modal */}
      {previewClip && (
        <div
          role="dialog"
          aria-modal="true"
          aria-label={`Preview ${previewClip.title}`}
          className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/80 p-4 backdrop-blur-sm"
        >
          <div className="glass-panel w-full max-w-2xl space-y-4 rounded-3xl p-5">
            <div className="flex items-center justify-between gap-2">
              <div>
                <h4 className="text-sm font-bold text-white">{previewClip.title}</h4>
                <p className="text-xs text-slate-400">
                  {previewClip.attribution_text} · {previewClip.duration}s · {previewClip.width}×{previewClip.height}
                  {previewClip.available_resolutions && previewClip.available_resolutions.length > 0
                    ? ` (${previewClip.available_resolutions.join(', ')})`
                    : ''}
                </p>
              </div>
              <button
                type="button"
                onClick={() => setPreviewClip(null)}
                aria-label="Close preview"
                className="rounded-lg p-1.5 text-slate-400 hover:bg-slate-800 hover:text-white"
              >
                <X className="h-5 w-5" aria-hidden="true" />
              </button>
            </div>
            <video
              controls
              autoPlay
              src={previewClip.preview_url}
              className="max-h-[400px] w-full rounded-2xl bg-black"
            />
            <div className="flex flex-wrap items-center justify-between gap-2">
              <a
                href={previewClip.source_url}
                target="_blank"
                rel="noopener noreferrer"
                className="inline-flex items-center gap-1 text-xs text-indigo-300 hover:underline"
              >
                View original on Coverr
                <ExternalLink className="h-3.5 w-3.5" aria-hidden="true" />
              </a>
              <button
                type="button"
                onClick={() => {
                  void handleSelectOrReplaceClip(previewClip)
                  setPreviewClip(null)
                }}
                className="rounded-xl bg-indigo-600 px-4 py-2 text-xs font-semibold text-white hover:bg-indigo-500"
              >
                {selectedClips.some((c) => c.external_id === previewClip.external_id)
                  ? 'Deselect Clip'
                  : 'Select Clip'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

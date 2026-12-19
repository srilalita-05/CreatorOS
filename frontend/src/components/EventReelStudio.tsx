import { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import {
  AlertCircle,
  ArrowDown,
  ArrowUp,
  CheckCircle2,
  Download,
  FileText,
  Film,
  Image as ImageIcon,
  Layers,
  Loader2,
  Mic,
  Music,
  Play,
  Plus,
  RefreshCw,
  Save,
  Sparkles,
  Trash2,
  Upload,
  Video,
  Volume2,
  VolumeX,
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
  EventAudioMode,
  EventDetectedSceneItem,
  EventMediaAssetItem,
  EventProjectItem,
  EventReelCapabilities,
  EventStylePreset,
  StoryboardSlotItem,
  TTSVoiceInfo,
} from '../types/api'

const ACTIVE_STATUSES = new Set([
  'queued',
  'extracting_scenes',
  'analyzing_footage',
  'planning_storyboard',
  'preparing_audio',
  'rendering',
  'finalizing',
])

const PROGRESS_PIPELINE_STEPS = [
  { key: 'upload', label: '1. Uploading Videos' },
  { key: 'extracting_scenes', label: '2. Extracting Scenes' },
  { key: 'analyzing_footage', label: '3. Analyzing Footage' },
  { key: 'planning_storyboard', label: '4. Generating Storyboard' },
  { key: 'preparing_audio', label: '5. Preparing Audio' },
  { key: 'rendering', label: '6. Rendering Video' },
  { key: 'completed', label: '7. Finalizing Output' },
]

function formatBytes(bytes: number): string {
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)}\u00a0KB`
  return `${(bytes / (1024 * 1024)).toFixed(2)}\u00a0MB`
}

export function EventReelStudio() {
  const { showToast } = useToast()

  const [caps, setCaps] = useState<EventReelCapabilities | null>(null)
  const [voices, setVoices] = useState<TTSVoiceInfo[]>([])
  const [projects, setProjects] = useState<EventProjectItem[]>([])
  const [activeProject, setActiveProject] = useState<EventProjectItem | null>(null)

  // Step 1: Event Brief
  const [eventName, setEventName] = useState('')
  const [eventDescription, setEventDescription] = useState('')
  const [eventDate, setEventDate] = useState('')
  const [eventLocation, setEventLocation] = useState('')
  const [organizer, setOrganizer] = useState('')
  const [highlightsRaw, setHighlightsRaw] = useState('')
  const [brandColor, setBrandColor] = useState('#4F46E5')

  // Step 3: Video Preferences & Instructions
  const [targetDuration, setTargetDuration] = useState(60)
  const [aspectRatio, setAspectRatio] = useState<'9:16' | '16:9' | '1:1'>('9:16')
  const [stylePreset, setStylePreset] = useState<EventStylePreset>('professional')
  const [audioMode, setAudioMode] = useState<EventAudioMode>('narration_and_music')
  const [musicTrackKey, setMusicTrackKey] = useState('uplifting_tech')
  const [ttsVoice, setTtsVoice] = useState('en-US-AriaNeural')
  const [captionsEnabled, setCaptionsEnabled] = useState(true)
  const [includeTitleCards, setIncludeTitleCards] = useState(true)
  const [includeOriginalAudio, setIncludeOriginalAudio] = useState(false)
  const [useEventLogo, setUseEventLogo] = useState(true)
  const [customInstructions, setCustomInstructions] = useState('')

  // Step 2: Upload states
  const [savingBrief, setSavingBrief] = useState(false)
  const [uploadingVideos, setUploadingVideos] = useState(false)
  const [uploadStatusText, setUploadStatusText] = useState('')
  const [uploadPercent, setUploadPercent] = useState(0)
  const [uploadingKind, setUploadingKind] = useState<string | null>(null)
  const [thumbUrls, setThumbUrls] = useState<Record<number, string>>({})
  const thumbUrlsRef = useRef<Record<number, string>>({})

  // Step 4: Storyboard editable state
  const [storyboardTitleCard, setStoryboardTitleCard] = useState('')
  const [storyboardSubtitle, setStoryboardSubtitle] = useState('')
  const [storyboardOutroCard, setStoryboardOutroCard] = useState('')
  const [storyboardNarration, setStoryboardNarration] = useState('')
  const [storyboardSlots, setStoryboardSlots] = useState<StoryboardSlotItem[]>([])
  const [savingStoryboard, setSavingStoryboard] = useState(false)
  const [submittingJob, setSubmittingJob] = useState(false)

  // Output video player & clip preview state
  const [finalVideoUrl, setFinalVideoUrl] = useState<string | null>(null)
  const [loadingPlayer, setLoadingPlayer] = useState(false)
  const finalUrlRef = useRef<string | null>(null)
  const [previewSlot, setPreviewSlot] = useState<{ label: string; assetId: number; start: number } | null>(null)
  const [previewBlobUrl, setPreviewBlobUrl] = useState<string | null>(null)
  const previewUrlRef = useRef<string | null>(null)

  const syncProjectIntoState = useCallback((p: EventProjectItem) => {
    setActiveProject(p)
    setEventName(p.event_name)
    setEventDescription(p.event_description)
    setEventDate(p.event_date)
    setEventLocation(p.event_location)
    setOrganizer(p.organizer)
    setHighlightsRaw((p.highlights || []).join(', '))
    setBrandColor(p.brand_color || '#4F46E5')
    setTargetDuration(p.target_duration_seconds)
    setAspectRatio(p.aspect_ratio)
    setStylePreset(p.style_preset)
    setAudioMode(p.audio_mode)
    setMusicTrackKey(p.music_track_key || 'uplifting_tech')
    setTtsVoice(p.tts_voice || 'en-US-AriaNeural')
    setCaptionsEnabled(p.captions_enabled)
    setIncludeTitleCards(p.include_title_cards)
    setIncludeOriginalAudio(p.include_original_audio)
    setUseEventLogo(p.use_event_logo)
    setCustomInstructions(p.custom_instructions)

    const edl = p.storyboard_edl || {}
    setStoryboardTitleCard(edl.title_card_text || p.event_name)
    setStoryboardSubtitle(edl.title_card_subtitle || '')
    setStoryboardOutroCard(edl.outro_card_text || p.event_name)
    setStoryboardNarration(edl.narration_script || '')
    setStoryboardSlots(edl.timeline_clips || [])
  }, [])

  const loadWorkspace = useCallback(async () => {
    try {
      const [capRes, projRes, voiceRes] = await Promise.all([
        apiClient.get<EventReelCapabilities>('/event-projects/capabilities'),
        apiClient.get<EventProjectItem[]>('/event-projects'),
        apiClient.get<TTSVoiceInfo[]>('/audio/voices').catch(() => ({ data: [] as TTSVoiceInfo[] })),
      ])
      setCaps(capRes.data)
      const projList = Array.isArray(projRes.data) ? projRes.data : []
      const voiceList = Array.isArray(voiceRes.data) ? voiceRes.data : []
      setProjects(projList)
      setVoices(voiceList)
      if (
        Array.isArray(capRes.data?.bundled_music_tracks) &&
        capRes.data.bundled_music_tracks.length > 0 &&
        !musicTrackKey
      ) {
        setMusicTrackKey(capRes.data.bundled_music_tracks[0].key)
      }
      if (projList.length > 0 && !activeProject) {
        syncProjectIntoState(projList[0])
      }
    } catch (err) {
      showToast(extractApiError(err, 'Failed to load Event Reel Studio'), 'error')
    }
  }, [activeProject, musicTrackKey, showToast, syncProjectIntoState])

  useEffect(() => {
    void loadWorkspace()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  // Fetch authorized thumbnail blob URLs cleanly
  const assetThumbKey = useMemo(() => {
    if (!activeProject) return ''
    return activeProject.assets
      .filter((a) => a.thumbnail_ready)
      .map((a) => `${a.id}:${a.updated_at}`)
      .join('|')
  }, [activeProject])

  useEffect(() => {
    let cancelled = false
    async function loadThumbs() {
      if (!activeProject) return
      const readyAssets = activeProject.assets.filter((a) => a.thumbnail_ready)
      for (const a of readyAssets) {
        if (thumbUrlsRef.current[a.id]) continue
        try {
          const url = await fetchAuthorizedBlobUrl(
            `/event-projects/${activeProject.id}/assets/${a.id}/thumbnail`
          )
          if (cancelled) {
            URL.revokeObjectURL(url)
            return
          }
          thumbUrlsRef.current[a.id] = url
          setThumbUrls((prev) => ({ ...prev, [a.id]: url }))
        } catch {
          // ignore unavailable thumbnail
        }
      }
    }
    void loadThumbs()
    return () => {
      cancelled = true
    }
  }, [activeProject?.id, assetThumbKey, activeProject])

  useEffect(() => {
    return () => {
      Object.values(thumbUrlsRef.current).forEach((u) => URL.revokeObjectURL(u))
      thumbUrlsRef.current = {}
    }
  }, [])

  // Poll active project job progress every 1.2s
  const projectStatus = activeProject?.status
  const projectId = activeProject?.id

  useEffect(() => {
    if (!projectId || !projectStatus || !ACTIVE_STATUSES.has(projectStatus)) return
    const timer = window.setInterval(async () => {
      try {
        const res = await apiClient.get<EventProjectItem>(`/event-projects/${projectId}`)
        syncProjectIntoState(res.data)
        setProjects((prev) => prev.map((p) => (p.id === res.data.id ? res.data : p)))
        if (res.data.status === 'completed') {
          showToast('Event highlight reel rendered successfully!', 'success')
        } else if (res.data.status === 'storyboard_ready') {
          showToast('AI storyboard generated! Review clips or render directly.', 'success')
        } else if (res.data.status === 'failed') {
          showToast(res.data.error_message || 'Event processing failed.', 'error')
        }
      } catch {
        // Ignore transient poll errors
      }
    }, 1200)
    return () => window.clearInterval(timer)
  }, [projectId, projectStatus, showToast, syncProjectIntoState])

  // Load authorized MP4 blob URL when output is ready
  useEffect(() => {
    let cancelled = false
    async function loadFinalStream() {
      if (finalUrlRef.current) {
        URL.revokeObjectURL(finalUrlRef.current)
        finalUrlRef.current = null
      }
      setFinalVideoUrl(null)
      if (!activeProject?.output_ready) return

      setLoadingPlayer(true)
      try {
        const url = await fetchAuthorizedBlobUrl(`/event-projects/${activeProject.id}/file`)
        if (cancelled) {
          URL.revokeObjectURL(url)
          return
        }
        finalUrlRef.current = url
        setFinalVideoUrl(url)
      } catch (err) {
        if (!cancelled) {
          showToast(extractApiError(err, 'Failed to stream rendered event video'), 'error')
        }
      } finally {
        if (!cancelled) setLoadingPlayer(false)
      }
    }
    void loadFinalStream()
    return () => {
      cancelled = true
      if (finalUrlRef.current) {
        URL.revokeObjectURL(finalUrlRef.current)
        finalUrlRef.current = null
      }
    }
  }, [activeProject?.id, activeProject?.output_ready, activeProject?.updated_at, showToast])

  const parsedHighlights = useMemo(
    () =>
      highlightsRaw
        .split(/[\n,]/)
        .map((s) => s.trim())
        .filter(Boolean)
        .slice(0, 20),
    [highlightsRaw]
  )

  const videoAssets = useMemo(
    () => (activeProject?.assets || []).filter((a) => a.asset_kind === 'video'),
    [activeProject]
  )
  const voiceoverAsset = useMemo(
    () =>
      (activeProject?.assets || []).find(
        (a) => a.asset_kind === 'voiceover' && a.id === activeProject?.voiceover_asset_id
      ) || null,
    [activeProject]
  )
  const musicAsset = useMemo(
    () =>
      (activeProject?.assets || []).find(
        (a) => a.asset_kind === 'music' && a.id === activeProject?.music_asset_id
      ) || null,
    [activeProject]
  )
  const logoAsset = useMemo(
    () =>
      (activeProject?.assets || []).find(
        (a) => a.asset_kind === 'logo' && a.id === activeProject?.logo_asset_id
      ) || null,
    [activeProject]
  )
  const allDetectedScenes = useMemo<EventDetectedSceneItem[]>(() => {
    return videoAssets.flatMap((v) => v.scenes || [])
  }, [videoAssets])

  const isBusy = Boolean(activeProject && ACTIVE_STATUSES.has(activeProject.status))

  const handleNewDraft = () => {
    setActiveProject(null)
    setEventName('')
    setEventDescription('')
    setEventDate('')
    setEventLocation('')
    setOrganizer('')
    setHighlightsRaw('')
    setCustomInstructions('')
    setStoryboardSlots([])
    setStoryboardNarration('')
    setFinalVideoUrl(null)
  }

  const persistProject = async (): Promise<EventProjectItem | null> => {
    const cleanName = eventName.trim()
    if (cleanName.length < 2) {
      showToast('Enter an Event Name (at least 2 characters) first.', 'error')
      return null
    }
    setSavingBrief(true)
    const body = {
      event_name: cleanName,
      event_description: eventDescription.trim(),
      event_date: eventDate.trim(),
      event_location: eventLocation.trim(),
      organizer: organizer.trim(),
      highlights: parsedHighlights,
      target_duration_seconds: Math.max(10, Math.min(300, Number(targetDuration) || 60)),
      aspect_ratio: aspectRatio,
      style_preset: stylePreset,
      custom_instructions: customInstructions.trim(),
      audio_mode: audioMode,
      narration_source: voiceoverAsset ? 'uploaded_voiceover' : 'auto',
      music_track_key: musicTrackKey,
      tts_voice: ttsVoice,
      include_original_audio: includeOriginalAudio,
      captions_enabled: captionsEnabled,
      include_title_cards: includeTitleCards,
      use_event_logo: useEventLogo,
      brand_color: brandColor,
    }
    try {
      if (activeProject) {
        const res = await apiClient.patch<EventProjectItem>(
          `/event-projects/${activeProject.id}`,
          body
        )
        syncProjectIntoState(res.data)
        setProjects((prev) => prev.map((p) => (p.id === res.data.id ? res.data : p)))
        return res.data
      } else {
        const res = await apiClient.post<EventProjectItem>('/event-projects', body)
        syncProjectIntoState(res.data)
        setProjects((prev) => [res.data, ...prev])
        showToast(`Created event project "${res.data.event_name}".`, 'success')
        return res.data
      }
    } catch (err) {
      showToast(extractApiError(err, 'Failed to save event project settings'), 'error')
      return null
    } finally {
      setSavingBrief(false)
    }
  }

  const refreshActiveProject = async (pid: number) => {
    const res = await apiClient.get<EventProjectItem>(`/event-projects/${pid}`)
    syncProjectIntoState(res.data)
    setProjects((prev) => prev.map((p) => (p.id === res.data.id ? res.data : p)))
  }

  const handleUploadVideos = async (fileList: FileList | null) => {
    if (!fileList || fileList.length === 0) return
    const proj = activeProject || (await persistProject())
    if (!proj) return

    const files = Array.from(fileList)
    setUploadingVideos(true)
    try {
      for (let i = 0; i < files.length; i++) {
        const f = files[i]
        setUploadStatusText(`Uploading video ${i + 1} of ${files.length}: ${f.name}`)
        setUploadPercent(0)
        const form = new FormData()
        form.append('asset_kind', 'video')
        form.append('files', f)
        await apiClient.post(`/event-projects/${proj.id}/assets`, form, {
          headers: { 'Content-Type': 'multipart/form-data' },
          timeout: 300000,
          onUploadProgress: (evt) => {
            if (evt.total) setUploadPercent(Math.round((evt.loaded / evt.total) * 100))
          },
        })
      }
      await refreshActiveProject(proj.id)
      showToast(`Uploaded ${files.length} event video clip(s).`, 'success')
    } catch (err) {
      showToast(extractApiError(err, 'Video upload validation failed'), 'error')
      await refreshActiveProject(proj.id)
    } finally {
      setUploadingVideos(false)
      setUploadStatusText('')
      setUploadPercent(0)
    }
  }

  const handleUploadSingleAsset = async (
    kind: 'voiceover' | 'music' | 'logo',
    fileList: FileList | null
  ) => {
    if (!fileList || fileList.length === 0) return
    const proj = activeProject || (await persistProject())
    if (!proj) return

    setUploadingKind(kind)
    const form = new FormData()
    form.append('asset_kind', kind)
    form.append('files', fileList[0])
    try {
      await apiClient.post(`/event-projects/${proj.id}/assets`, form, {
        headers: { 'Content-Type': 'multipart/form-data' },
        timeout: 180000,
      })
      await refreshActiveProject(proj.id)
      showToast(`Uploaded ${kind} asset successfully.`, 'success')
    } catch (err) {
      showToast(extractApiError(err, `Failed to upload ${kind}`), 'error')
    } finally {
      setUploadingKind(null)
    }
  }

  const handleRemoveAsset = async (assetId: number) => {
    if (!activeProject) return
    try {
      await apiClient.delete(`/event-projects/${activeProject.id}/assets/${assetId}`)
      const oldUrl = thumbUrlsRef.current[assetId]
      if (oldUrl) {
        URL.revokeObjectURL(oldUrl)
        delete thumbUrlsRef.current[assetId]
      }
      await refreshActiveProject(activeProject.id)
      showToast('Media asset removed.', 'info')
    } catch (err) {
      showToast(extractApiError(err, 'Could not remove media asset'), 'error')
    }
  }

  const handleGenerateStoryboard = async () => {
    const saved = await persistProject()
    if (!saved) return
    if (videoAssets.length === 0) {
      showToast('Upload at least one event video clip first.', 'error')
      return
    }
    setSubmittingJob(true)
    try {
      const res = await apiClient.post<EventProjectItem>(
        `/event-projects/${saved.id}/storyboard`,
        { allow_preview_fallback: false }
      )
      syncProjectIntoState(res.data)
      showToast('AI analysis & storyboard generation started…', 'info')
    } catch (err) {
      showToast(extractApiError(err, 'Could not start AI storyboard generation'), 'error')
    } finally {
      setSubmittingJob(false)
    }
  }

  const handleGenerateFullReel = async (autoPipeline = true) => {
    const saved = await persistProject()
    if (!saved) return
    if (videoAssets.length === 0) {
      showToast('Upload at least one event video clip first.', 'error')
      return
    }
    setSubmittingJob(true)
    try {
      if (!autoPipeline && storyboardSlots.length > 0) {
        await apiClient.patch(`/event-projects/${saved.id}/storyboard`, {
          title_card_text: storyboardTitleCard,
          title_card_subtitle: storyboardSubtitle,
          outro_card_text: storyboardOutroCard,
          narration_script: storyboardNarration,
          timeline_clips: storyboardSlots,
        })
      }
      const res = await apiClient.post<EventProjectItem>(
        `/event-projects/${saved.id}/render`,
        {
          allow_preview_fallback: false,
          auto_generate_pipeline: autoPipeline,
        }
      )
      syncProjectIntoState(res.data)
      showToast('Event highlight reel pipeline started in background…', 'info')
    } catch (err) {
      showToast(extractApiError(err, 'Could not start rendering'), 'error')
    } finally {
      setSubmittingJob(false)
    }
  }

  const handleSaveStoryboardEdits = async () => {
    if (!activeProject || storyboardSlots.length === 0) return
    setSavingStoryboard(true)
    try {
      const normalized = storyboardSlots.map((sl, idx) => ({
        ...sl,
        slot_index: idx,
        transition: idx === 0 ? 'none' : sl.transition,
      }))
      const res = await apiClient.patch<EventProjectItem>(
        `/event-projects/${activeProject.id}/storyboard`,
        {
          title_card_text: storyboardTitleCard,
          title_card_subtitle: storyboardSubtitle,
          outro_card_text: storyboardOutroCard,
          narration_script: storyboardNarration,
          timeline_clips: normalized,
        }
      )
      syncProjectIntoState(res.data)
      showToast('Storyboard edits saved.', 'success')
    } catch (err) {
      showToast(extractApiError(err, 'Failed to save storyboard'), 'error')
    } finally {
      setSavingStoryboard(false)
    }
  }

  const moveSlot = (index: number, dir: -1 | 1) => {
    const target = index + dir
    if (target < 0 || target >= storyboardSlots.length) return
    const copy = [...storyboardSlots]
    const [moved] = copy.splice(index, 1)
    copy.splice(target, 0, moved)
    setStoryboardSlots(copy.map((s, idx) => ({ ...s, slot_index: idx })))
  }

  const removeSlot = (index: number) => {
    if (storyboardSlots.length <= 1) {
      showToast('Storyboard must contain at least one clip.', 'error')
      return
    }
    setStoryboardSlots(
      storyboardSlots.filter((_, idx) => idx !== index).map((s, idx) => ({ ...s, slot_index: idx }))
    )
  }

  useEffect(() => {
    let cancelled = false
    async function loadClipPreview() {
      if (previewUrlRef.current) {
        URL.revokeObjectURL(previewUrlRef.current)
        previewUrlRef.current = null
      }
      setPreviewBlobUrl(null)
      if (!previewSlot || !activeProject) return
      try {
        const url = await fetchAuthorizedBlobUrl(
          `/event-projects/${activeProject.id}/assets/${previewSlot.assetId}/file`
        )
        if (cancelled) {
          URL.revokeObjectURL(url)
          return
        }
        previewUrlRef.current = url
        setPreviewBlobUrl(url)
      } catch (err) {
        if (!cancelled) showToast(extractApiError(err, 'Could not load clip preview'), 'error')
      }
    }
    void loadClipPreview()
    return () => {
      cancelled = true
      if (previewUrlRef.current) {
        URL.revokeObjectURL(previewUrlRef.current)
        previewUrlRef.current = null
      }
    }
  }, [previewSlot, activeProject?.id, activeProject, showToast])

  const handleDownloadMP4 = async () => {
    if (!activeProject) return
    try {
      const slug = (activeProject.event_name || 'event_reel').replace(/[^A-Za-z0-9_-]+/g, '_').slice(0, 44)
      await downloadAuthorizedFile(`/event-projects/${activeProject.id}/file?download=true`, `${slug}.mp4`)
    } catch (err) {
      showToast(extractApiError(err, 'MP4 download failed'), 'error')
    }
  }

  const handleDownloadSRT = async () => {
    if (!activeProject) return
    try {
      const slug = (activeProject.event_name || 'event_reel').replace(/[^A-Za-z0-9_-]+/g, '_').slice(0, 44)
      await downloadAuthorizedFile(`/event-projects/${activeProject.id}/subtitles.srt`, `${slug}.srt`)
    } catch (err) {
      showToast(extractApiError(err, 'Subtitle SRT download failed'), 'error')
    }
  }

  const assetMap = useMemo(() => {
    const map = new Map<number, EventMediaAssetItem>()
    for (const a of activeProject?.assets || []) map.set(a.id, a)
    return map
  }, [activeProject])

  const activeStageIndex = useMemo(() => {
    if (!activeProject) return -1
    const st = activeProject.progress_stage || activeProject.status
    const idx = PROGRESS_PIPELINE_STEPS.findIndex((s) => s.key === st)
    if (activeProject.status === 'completed') return PROGRESS_PIPELINE_STEPS.length - 1
    if (activeProject.status === 'storyboard_ready') return 3
    return idx >= 0 ? idx : 0
  }, [activeProject])

  return (
    <div className="space-y-6">
      {/* Capabilities Banner */}
      {caps && (
        <div className="flex flex-wrap items-center gap-2 rounded-2xl border border-slate-800/80 bg-slate-900/50 px-4 py-2.5 text-xs text-slate-300">
          <AlertCircle className="h-4 w-4 shrink-0 text-indigo-400" aria-hidden="true" />
          <span>
            Gemini Multimodal:{' '}
            <strong className={caps.gemini_configured ? 'text-emerald-300' : 'text-amber-300'}>
              {caps.gemini_configured ? 'Ready' : 'API key required'}
            </strong>
          </span>
          <span aria-hidden="true">·</span>
          <span>
            Whisper Speech:{' '}
            <strong className={caps.groq_whisper_configured ? 'text-emerald-300' : 'text-slate-300'}>
              {caps.groq_whisper_configured ? 'Ready' : 'Visual-only mode'}
            </strong>
          </span>
          <span aria-hidden="true">·</span>
          <span>
            FFmpeg Engine:{' '}
            <strong className={caps.ffmpeg_available ? 'text-emerald-300' : 'text-rose-300'}>
              {caps.ffmpeg_available ? 'Ready' : 'Unavailable'}
            </strong>
          </span>
          <span aria-hidden="true">·</span>
          <span className="tabular-nums text-slate-400">
            Limits: up to {caps.max_project_videos} videos ({caps.max_video_file_mb} MB each)
          </span>
        </div>
      )}

      {/* Step 1: Event Project & Details */}
      <section className="glass-panel space-y-4 rounded-3xl p-5 sm:p-6">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="text-base font-bold text-white">1. Event Information &amp; Project Setup</h2>
            <p className="text-xs text-slate-400">
              Provide event details so the multimodal AI understands participants, demos, and branding.
            </p>
          </div>
          <div className="flex flex-wrap items-center gap-2">
            <select
              aria-label="Saved event projects"
              value={activeProject?.id ?? ''}
              onChange={(e) => {
                const found = projects.find((p) => p.id === Number(e.target.value))
                if (found) syncProjectIntoState(found)
              }}
              className="rounded-xl border border-slate-700 bg-slate-950/75 px-3 py-1.5 text-xs text-white"
            >
              <option value="">— New Event Reel Draft —</option>
              {projects.map((p) => (
                <option key={p.id} value={p.id}>
                  #{p.id} · {p.event_name} ({p.status})
                </option>
              ))}
            </select>
            <button
              type="button"
              onClick={handleNewDraft}
              disabled={isBusy}
              className="inline-flex items-center gap-1 rounded-xl border border-slate-700 bg-slate-900 px-3 py-1.5 text-xs font-semibold text-slate-200 hover:bg-slate-800 disabled:opacity-50"
            >
              <Plus className="h-3.5 w-3.5" aria-hidden="true" />
              New Event Project
            </button>
            <button
              type="button"
              onClick={() => void persistProject()}
              disabled={savingBrief || isBusy}
              className="inline-flex items-center gap-1 rounded-xl border border-indigo-500/40 bg-indigo-500/15 px-3 py-1.5 text-xs font-semibold text-indigo-100 hover:bg-indigo-500/25 disabled:opacity-50"
            >
              {savingBrief ? <Loader2 className="h-3.5 w-3.5 animate-spin" aria-hidden="true" /> : <Save className="h-3.5 w-3.5" aria-hidden="true" />}
              {activeProject ? 'Save Project' : 'Create Project'}
            </button>
          </div>
        </div>

        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          <div className="sm:col-span-2">
            <label htmlFor="ev-name" className="mb-1 block text-[11px] font-medium text-slate-300">
              Event Name *
            </label>
            <input
              id="ev-name"
              type="text"
              value={eventName}
              onChange={(e) => setEventName(e.target.value)}
              placeholder="e.g. Microsoft Hackathon 2026"
              className="w-full rounded-xl border border-slate-700 bg-slate-950/75 px-3 py-2 text-xs text-white"
            />
          </div>
          <div>
            <label htmlFor="ev-date" className="mb-1 block text-[11px] font-medium text-slate-300">
              Event Date
            </label>
            <input
              id="ev-date"
              type="text"
              value={eventDate}
              onChange={(e) => setEventDate(e.target.value)}
              placeholder="e.g. Dec 19–20, 2026"
              className="w-full rounded-xl border border-slate-700 bg-slate-950/75 px-3 py-2 text-xs text-white"
            />
          </div>
          <div>
            <label htmlFor="ev-location" className="mb-1 block text-[11px] font-medium text-slate-300">
              Location
            </label>
            <input
              id="ev-location"
              type="text"
              value={eventLocation}
              onChange={(e) => setEventLocation(e.target.value)}
              placeholder="e.g. Hyderabad Campus"
              className="w-full rounded-xl border border-slate-700 bg-slate-950/75 px-3 py-2 text-xs text-white"
            />
          </div>
        </div>

        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          <div>
            <label htmlFor="ev-org" className="mb-1 block text-[11px] font-medium text-slate-300">
              Organizer
            </label>
            <input
              id="ev-org"
              type="text"
              value={organizer}
              onChange={(e) => setOrganizer(e.target.value)}
              placeholder="e.g. Microsoft Reactor"
              className="w-full rounded-xl border border-slate-700 bg-slate-950/75 px-3 py-2 text-xs text-white"
            />
          </div>
          <div className="sm:col-span-2">
            <label htmlFor="ev-highlights" className="mb-1 block text-[11px] font-medium text-slate-300">
              Key Highlights (comma-separated)
            </label>
            <input
              id="ev-highlights"
              type="text"
              value={highlightsRaw}
              onChange={(e) => setHighlightsRaw(e.target.value)}
              placeholder="Keynote kickoff, Overnight coding, Team debugging, Live project demos"
              className="w-full rounded-xl border border-slate-700 bg-slate-950/75 px-3 py-2 text-xs text-white"
            />
          </div>
          <div>
            <label htmlFor="ev-color" className="mb-1 block text-[11px] font-medium text-slate-300">
              Brand Accent Color
            </label>
            <div className="flex items-center gap-2">
              <input
                id="ev-color"
                type="color"
                value={brandColor}
                onChange={(e) => setBrandColor(e.target.value)}
                className="h-9 w-12 cursor-pointer rounded-lg border border-slate-700 bg-slate-950 p-1"
              />
              <span className="font-mono text-xs text-slate-300">{brandColor}</span>
            </div>
          </div>
        </div>

        <div>
          <label htmlFor="ev-desc" className="mb-1 block text-[11px] font-medium text-slate-300">
            Event Description &amp; Context
          </label>
          <textarea
            id="ev-desc"
            rows={2}
            value={eventDescription}
            onChange={(e) => setEventDescription(e.target.value)}
            placeholder="Describe the hackathon goals, participants, and themes captured in your footage…"
            className="w-full rounded-xl border border-slate-700 bg-slate-950/75 px-3 py-2 text-xs text-white"
          />
        </div>
      </section>

      {/* Step 2: Upload Media (Multiple Videos + Optional Voiceover, Music, Logo) */}
      <section className="glass-panel space-y-5 rounded-3xl p-5 sm:p-6">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="text-base font-bold text-white">
              2. Upload Event Footage &amp; Optional Media ({videoAssets.length}
              {caps ? ` / ${caps.max_project_videos}` : ''} videos)
            </h2>
            <p className="text-xs text-slate-400">
              Upload ~5 raw videos covering activities, coding, discussions, and demos, plus optional voice/music/logo.
            </p>
          </div>
          <label className="inline-flex cursor-pointer items-center gap-2 rounded-xl bg-blue-600 px-4 py-2 text-xs font-semibold text-white hover:bg-blue-500">
            <Upload className="h-3.5 w-3.5" aria-hidden="true" />
            <span>{uploadingVideos ? 'Uploading…' : 'Upload Multiple Videos'}</span>
            <input
              type="file"
              multiple
              accept=".mp4,.mov,.mkv,.webm,.m4v,.avi"
              disabled={uploadingVideos || isBusy}
              onChange={(e) => {
                void handleUploadVideos(e.target.files)
                e.target.value = ''
              }}
              className="sr-only"
              aria-label="Upload multiple event videos"
            />
          </label>
        </div>

        {uploadingVideos && (
          <div className="space-y-1.5 rounded-xl border border-blue-500/35 bg-blue-950/25 p-3 text-xs text-blue-100">
            <div className="flex justify-between">
              <span>{uploadStatusText}</span>
              <span className="font-mono tabular-nums">{uploadPercent}%</span>
            </div>
            <div className="h-2 w-full overflow-hidden rounded-full bg-slate-800">
              <div
                className="h-full bg-blue-500 transition-all"
                style={{ width: `${uploadPercent}%` }}
              />
            </div>
          </div>
        )}

        {videoAssets.length === 0 ? (
          <div className="rounded-2xl border border-dashed border-slate-800 p-6 text-center text-xs text-slate-400">
            No event videos uploaded yet. Select multiple video clips above to begin.
          </div>
        ) : (
          <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
            {videoAssets.map((asset) => (
              <div
                key={asset.id}
                className="glass-panel-subtle flex items-start gap-3 rounded-2xl p-3 text-xs"
              >
                <div className="h-16 w-24 shrink-0 overflow-hidden rounded-lg bg-slate-950">
                  {thumbUrls[asset.id] ? (
                    <img
                      src={thumbUrls[asset.id]}
                      alt={asset.original_filename}
                      className="h-full w-full object-cover"
                    />
                  ) : (
                    <div className="flex h-full w-full items-center justify-center text-slate-600">
                      <Film className="h-5 w-5" aria-hidden="true" />
                    </div>
                  )}
                </div>
                <div className="min-w-0 flex-1 space-y-1">
                  <div className="truncate font-semibold text-white" title={asset.original_filename}>
                    {asset.original_filename}
                  </div>
                  <div className="text-[11px] text-slate-400 tabular-nums">
                    {asset.duration_seconds.toFixed(1)}s · {asset.width}×{asset.height} ·{' '}
                    {formatBytes(asset.size_bytes)}
                  </div>
                  <div className="flex flex-wrap items-center gap-1.5 text-[10px]">
                    <span
                      className={`rounded-full px-2 py-0.5 font-medium ${
                        asset.validation_status === 'valid'
                          ? 'bg-emerald-500/15 text-emerald-300'
                          : 'bg-rose-500/15 text-rose-300'
                      }`}
                    >
                      {asset.validation_status}
                    </span>
                    <span className="rounded-full bg-slate-800 px-2 py-0.5 text-slate-300">
                      {asset.has_audio_stream ? 'Audio present' : 'Silent clip'}
                    </span>
                    <span className="rounded-full bg-indigo-500/20 px-2 py-0.5 text-indigo-200">
                      {asset.analysis_status}
                      {asset.scenes.length > 0 ? ` (${asset.scenes.length} scenes)` : ''}
                    </span>
                  </div>
                </div>
                <button
                  type="button"
                  disabled={isBusy}
                  onClick={() => void handleRemoveAsset(asset.id)}
                  aria-label={`Remove ${asset.original_filename}`}
                  className="rounded-lg p-1 text-slate-400 hover:bg-rose-500/15 hover:text-rose-300 disabled:opacity-40"
                >
                  <Trash2 className="h-3.5 w-3.5" aria-hidden="true" />
                </button>
              </div>
            ))}
          </div>
        )}

        {/* Optional Voiceover, Music & Logo Slots */}
        <div className="grid gap-3 md:grid-cols-3">
          {/* Voiceover upload */}
          <div className="glass-panel-subtle space-y-2 rounded-2xl p-3.5 text-xs">
            <div className="flex items-center justify-between font-semibold text-white">
              <span className="flex items-center gap-1.5">
                <Mic className="h-3.5 w-3.5 text-indigo-400" aria-hidden="true" />
                Optional Voiceover
              </span>
              {voiceoverAsset && (
                <button
                  type="button"
                  disabled={isBusy}
                  onClick={() => void handleRemoveAsset(voiceoverAsset.id)}
                  className="text-[11px] text-rose-300 hover:underline"
                >
                  Remove
                </button>
              )}
            </div>
            {voiceoverAsset ? (
              <div className="text-[11px] text-emerald-300">
                {voiceoverAsset.original_filename} ({voiceoverAsset.duration_seconds.toFixed(1)}s)
              </div>
            ) : (
              <p className="text-[11px] text-slate-400">
                Upload voice recording (or leave blank to use Edge TTS if narration is enabled).
              </p>
            )}
            <label className="inline-flex cursor-pointer items-center gap-1.5 rounded-lg border border-slate-700 bg-slate-900 px-3 py-1.5 text-[11px] font-medium text-slate-200 hover:bg-slate-800">
              {uploadingKind === 'voiceover' ? <Loader2 className="h-3 w-3 animate-spin" aria-hidden="true" /> : <Upload className="h-3 w-3" aria-hidden="true" />}
              <span>{voiceoverAsset ? 'Replace Voiceover' : 'Upload Voiceover'}</span>
              <input
                type="file"
                accept=".mp3,.wav,.m4a,.aac,.ogg,.flac"
                disabled={isBusy || uploadingKind === 'voiceover'}
                onChange={(e) => {
                  void handleUploadSingleAsset('voiceover', e.target.files)
                  e.target.value = ''
                }}
                className="sr-only"
                aria-label="Upload optional voiceover"
              />
            </label>
          </div>

          {/* Music upload / track picker */}
          <div className="glass-panel-subtle space-y-2 rounded-2xl p-3.5 text-xs">
            <div className="flex items-center justify-between font-semibold text-white">
              <span className="flex items-center gap-1.5">
                <Music className="h-3.5 w-3.5 text-emerald-400" aria-hidden="true" />
                Background Music
              </span>
              {musicAsset && (
                <button
                  type="button"
                  disabled={isBusy}
                  onClick={() => void handleRemoveAsset(musicAsset.id)}
                  className="text-[11px] text-rose-300 hover:underline"
                >
                  Use Built-in
                </button>
              )}
            </div>
            {musicAsset ? (
              <div className="text-[11px] text-emerald-300">
                Custom track: {musicAsset.original_filename} ({musicAsset.duration_seconds.toFixed(1)}s)
              </div>
            ) : (
              <select
                aria-label="Built-in background music track"
                value={musicTrackKey}
                onChange={(e) => setMusicTrackKey(e.target.value)}
                className="w-full rounded-lg border border-slate-700 bg-slate-950 px-2.5 py-1.5 text-[11px] text-white"
              >
                {(caps?.bundled_music_tracks || []).map((t) => (
                  <option key={t.key} value={t.key}>
                    {t.title} — {t.mood}
                  </option>
                ))}
              </select>
            )}
            <label className="inline-flex cursor-pointer items-center gap-1.5 rounded-lg border border-slate-700 bg-slate-900 px-3 py-1.5 text-[11px] font-medium text-slate-200 hover:bg-slate-800">
              {uploadingKind === 'music' ? <Loader2 className="h-3 w-3 animate-spin" aria-hidden="true" /> : <Upload className="h-3 w-3" aria-hidden="true" />}
              <span>{musicAsset ? 'Replace Music File' : 'Upload Custom Music'}</span>
              <input
                type="file"
                accept=".mp3,.wav,.m4a,.aac,.ogg,.flac"
                disabled={isBusy || uploadingKind === 'music'}
                onChange={(e) => {
                  void handleUploadSingleAsset('music', e.target.files)
                  e.target.value = ''
                }}
                className="sr-only"
                aria-label="Upload optional music track"
              />
            </label>
          </div>

          {/* Event Logo upload */}
          <div className="glass-panel-subtle space-y-2 rounded-2xl p-3.5 text-xs">
            <div className="flex items-center justify-between font-semibold text-white">
              <span className="flex items-center gap-1.5">
                <ImageIcon className="h-3.5 w-3.5 text-violet-400" aria-hidden="true" />
                Optional Event Logo
              </span>
              {logoAsset && (
                <button
                  type="button"
                  disabled={isBusy}
                  onClick={() => void handleRemoveAsset(logoAsset.id)}
                  className="text-[11px] text-rose-300 hover:underline"
                >
                  Remove
                </button>
              )}
            </div>
            {logoAsset ? (
              <div className="flex items-center gap-2 text-[11px] text-emerald-300">
                {thumbUrls[logoAsset.id] && (
                  <img
                    src={thumbUrls[logoAsset.id]}
                    alt="Event logo"
                    className="h-7 w-7 rounded object-contain bg-slate-950"
                  />
                )}
                <span className="truncate">{logoAsset.original_filename}</span>
              </div>
            ) : (
              <p className="text-[11px] text-slate-400">
                PNG/JPEG logo placed cleanly on intro/outro cards &amp; corner watermark.
              </p>
            )}
            <label className="inline-flex cursor-pointer items-center gap-1.5 rounded-lg border border-slate-700 bg-slate-900 px-3 py-1.5 text-[11px] font-medium text-slate-200 hover:bg-slate-800">
              {uploadingKind === 'logo' ? <Loader2 className="h-3 w-3 animate-spin" aria-hidden="true" /> : <Upload className="h-3 w-3" aria-hidden="true" />}
              <span>{logoAsset ? 'Replace Logo' : 'Upload Logo (PNG/JPG)'}</span>
              <input
                type="file"
                accept=".png,.jpg,.jpeg,.webp"
                disabled={isBusy || uploadingKind === 'logo'}
                onChange={(e) => {
                  void handleUploadSingleAsset('logo', e.target.files)
                  e.target.value = ''
                }}
                className="sr-only"
                aria-label="Upload optional event logo"
              />
            </label>
          </div>
        </div>
      </section>

      {/* Step 3: Video Preferences & Instructions */}
      <section className="glass-panel space-y-5 rounded-3xl p-5 sm:p-6">
        <h2 className="text-base font-bold text-white">3. Video Style, Audio &amp; AI Director Instructions</h2>

        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <div>
            <label htmlFor="ev-duration" className="mb-1 block text-[11px] font-medium text-slate-300">
              Preferred Duration (seconds)
            </label>
            <div className="mb-1.5 flex gap-1.5">
              {[30, 60, 90].map((sec) => (
                <button
                  key={sec}
                  type="button"
                  onClick={() => setTargetDuration(sec)}
                  className={`flex-1 rounded-lg border py-1 text-[11px] font-semibold ${
                    targetDuration === sec
                      ? 'border-indigo-500 bg-indigo-500/20 text-white'
                      : 'border-slate-700 bg-slate-900 text-slate-400'
                  }`}
                >
                  {sec}s
                </button>
              ))}
            </div>
            <input
              id="ev-duration"
              type="number"
              min={10}
              max={300}
              value={targetDuration}
              onChange={(e) => setTargetDuration(Number(e.target.value))}
              className="w-full rounded-xl border border-slate-700 bg-slate-950/75 px-3 py-1.5 text-xs text-white tabular-nums"
            />
          </div>

          <div>
            <label htmlFor="ev-aspect" className="mb-1 block text-[11px] font-medium text-slate-300">
              Aspect Ratio
            </label>
            <select
              id="ev-aspect"
              value={aspectRatio}
              onChange={(e) => setAspectRatio(e.target.value as '9:16' | '16:9' | '1:1')}
              className="w-full rounded-xl border border-slate-700 bg-slate-950/75 px-3 py-2 text-xs text-white"
            >
              <option value="9:16">9:16 Vertical (Reels / Shorts)</option>
              <option value="16:9">16:9 Widescreen (YouTube / Keynote)</option>
              <option value="1:1">1:1 Square (LinkedIn / Social)</option>
            </select>
          </div>

          <div>
            <label htmlFor="ev-style" className="mb-1 block text-[11px] font-medium text-slate-300">
              Video Style
            </label>
            <select
              id="ev-style"
              value={stylePreset}
              onChange={(e) => setStylePreset(e.target.value as EventStylePreset)}
              className="w-full rounded-xl border border-slate-700 bg-slate-950/75 px-3 py-2 text-xs text-white"
            >
              <option value="professional">Professional</option>
              <option value="cinematic">Cinematic</option>
              <option value="energetic">Energetic</option>
              <option value="documentary">Documentary</option>
              <option value="social_highlight">Social Media Highlight</option>
            </select>
          </div>

          <div>
            <label htmlFor="ev-audio-mode" className="mb-1 block text-[11px] font-medium text-slate-300">
              Audio Mode
            </label>
            <select
              id="ev-audio-mode"
              value={audioMode}
              onChange={(e) => setAudioMode(e.target.value as EventAudioMode)}
              className="w-full rounded-xl border border-slate-700 bg-slate-950/75 px-3 py-2 text-xs text-white"
            >
              <option value="narration_only">Narration Only</option>
              <option value="music_only">Background Music Only</option>
              <option value="narration_and_music">Narration + Music</option>
              <option value="silent">Silent (No Audio)</option>
            </select>
          </div>
        </div>

        {(audioMode === 'narration_only' || audioMode === 'narration_and_music') && !voiceoverAsset && (
          <div className="rounded-2xl border border-indigo-500/25 bg-indigo-950/20 p-3.5 text-xs">
            <label htmlFor="ev-tts-voice" className="mb-1 block text-[11px] font-medium text-indigo-200">
              Edge TTS Narration Voice (used automatically when no voiceover is uploaded)
            </label>
            <select
              id="ev-tts-voice"
              value={ttsVoice}
              onChange={(e) => setTtsVoice(e.target.value)}
              className="w-full rounded-xl border border-slate-700 bg-slate-950/80 px-3 py-2 text-xs text-white sm:max-w-md"
            >
              {voices.length === 0 ? (
                <option value="en-US-AriaNeural">en-US-AriaNeural · English (United States)</option>
              ) : (
                voices.slice(0, 80).map((v) => (
                  <option key={v.short_name} value={v.short_name}>
                    {v.short_name} · {v.language} ({v.gender})
                  </option>
                ))
              )}
            </select>
          </div>
        )}

        <div className="flex flex-wrap gap-4 text-xs text-slate-300">
          <label className="flex cursor-pointer items-center gap-2">
            <input
              type="checkbox"
              checked={captionsEnabled}
              onChange={(e) => setCaptionsEnabled(e.target.checked)}
              className="accent-indigo-500"
            />
            Generate captions &amp; subtitles (.srt + burned-in)
          </label>
          <label className="flex cursor-pointer items-center gap-2">
            <input
              type="checkbox"
              checked={includeTitleCards}
              onChange={(e) => setIncludeTitleCards(e.target.checked)}
              className="accent-indigo-500"
            />
            Add event intro &amp; outro title cards
          </label>
          <label className="flex cursor-pointer items-center gap-2">
            <input
              type="checkbox"
              checked={includeOriginalAudio}
              disabled={audioMode === 'silent'}
              onChange={(e) => setIncludeOriginalAudio(e.target.checked)}
              className="accent-indigo-500"
            />
            Include original clip audio (when not silent)
          </label>
          <label className="flex cursor-pointer items-center gap-2">
            <input
              type="checkbox"
              checked={useEventLogo}
              disabled={!logoAsset}
              onChange={(e) => setUseEventLogo(e.target.checked)}
              className="accent-indigo-500"
            />
            Overlay event logo
          </label>
        </div>

        <div>
          <label htmlFor="ev-instructions" className="mb-1 block text-[11px] font-medium text-slate-300">
            Custom AI Director Instructions
          </label>
          <textarea
            id="ev-instructions"
            rows={2}
            value={customInstructions}
            onChange={(e) => setCustomInstructions(e.target.value)}
            placeholder="e.g. Create a 60-second Microsoft Hackathon highlight reel. Start with the event introduction, show participants working, include team discussions and demos, and end with the event title."
            className="w-full rounded-xl border border-slate-700 bg-slate-950/75 px-3 py-2 text-xs text-white"
          />
        </div>

        <div className="flex flex-wrap items-center gap-3">
          <button
            type="button"
            disabled={isBusy || submittingJob || videoAssets.length === 0 || (caps !== null && !caps.ffmpeg_available)}
            onClick={() => void handleGenerateFullReel(true)}
            className="inline-flex items-center gap-2 rounded-xl bg-gradient-to-r from-indigo-600 via-blue-600 to-emerald-600 px-5 py-2.5 text-xs font-semibold text-white shadow-lg shadow-indigo-600/20 hover:opacity-95 disabled:opacity-50"
          >
            {submittingJob || isBusy ? <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" /> : <Sparkles className="h-4 w-4" aria-hidden="true" />}
            {isBusy ? 'Processing Event Reel…' : 'Generate Event Highlight Reel'}
          </button>

          <button
            type="button"
            disabled={isBusy || submittingJob || videoAssets.length === 0}
            onClick={() => void handleGenerateStoryboard()}
            className="inline-flex items-center gap-2 rounded-xl border border-indigo-500/40 bg-indigo-500/15 px-4 py-2.5 text-xs font-semibold text-indigo-100 hover:bg-indigo-500/25 disabled:opacity-50"
          >
            <Layers className="h-4 w-4" aria-hidden="true" />
            Analyze &amp; Preview AI Storyboard
          </button>
        </div>
      </section>

      {/* Stage-by-Stage Progress Tracker & Error Retry */}
      {activeProject && (isBusy || activeProject.status === 'failed') && (
        <section
          aria-live="polite"
          className={`space-y-4 rounded-3xl border p-5 text-xs ${
            activeProject.status === 'failed'
              ? 'border-rose-500/45 bg-rose-950/25 text-rose-100'
              : 'border-indigo-500/35 bg-slate-900/80 text-slate-200'
          }`}
        >
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="font-semibold">
              {activeProject.status === 'failed' ? 'Pipeline Interrupted / Failed' : 'AI Event Reel Pipeline Active'}
            </div>
            <span className="font-mono text-indigo-300 tabular-nums">{activeProject.progress_percent}%</span>
          </div>

          <div className="h-2 w-full overflow-hidden rounded-full bg-slate-800">
            <div
              className={`h-full transition-all duration-300 ${
                activeProject.status === 'failed'
                  ? 'bg-rose-500'
                  : 'bg-gradient-to-r from-indigo-500 via-blue-500 to-emerald-400'
              }`}
              style={{ width: `${Math.max(5, activeProject.progress_percent)}%` }}
            />
          </div>

          <div className="grid gap-2 sm:grid-cols-4 lg:grid-cols-7">
            {PROGRESS_PIPELINE_STEPS.map((st, idx) => {
              const reached = activeStageIndex >= idx
              const current = activeStageIndex === idx && isBusy
              return (
                <div
                  key={st.key}
                  className={`rounded-xl border px-2.5 py-2 text-[11px] ${
                    current
                      ? 'border-blue-400 bg-blue-500/20 text-white font-semibold'
                      : reached
                        ? 'border-emerald-500/40 bg-emerald-500/10 text-emerald-200'
                        : 'border-slate-800 bg-slate-950/50 text-slate-500'
                  }`}
                >
                  {st.label}
                </div>
              )
            })}
          </div>

          <p className="text-slate-300">{activeProject.error_message || activeProject.progress_message}</p>

          {activeProject.status === 'failed' && (
            <button
              type="button"
              onClick={() => void handleGenerateFullReel(storyboardSlots.length === 0)}
              className="inline-flex items-center gap-1.5 rounded-xl bg-rose-600 px-4 py-2 text-xs font-semibold text-white hover:bg-rose-500"
            >
              <RefreshCw className="h-3.5 w-3.5" aria-hidden="true" />
              Retry Failed Job (Files &amp; Storyboard Preserved)
            </button>
          )}
        </section>
      )}

      {/* Detected Scenes Summary */}
      {allDetectedScenes.length > 0 && (
        <section className="glass-panel space-y-3 rounded-3xl p-5 sm:p-6">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-bold text-white">
              Multimodal AI Scene Analysis ({allDetectedScenes.length} scenes detected across {videoAssets.length} videos)
            </h3>
          </div>
          <div className="grid gap-2.5 sm:grid-cols-2 lg:grid-cols-3">
            {allDetectedScenes.slice(0, 12).map((sc) => {
              const srcAsset = assetMap.get(sc.media_asset_id)
              return (
                <div key={sc.id} className="glass-panel-subtle space-y-1 rounded-xl p-3 text-xs">
                  <div className="flex items-center justify-between gap-2">
                    <span className="rounded bg-indigo-500/20 px-2 py-0.5 text-[10px] font-semibold text-indigo-200">
                      {sc.activity_type.replace(/_/g, ' ')}
                    </span>
                    <span className="font-mono text-[10px] text-slate-400 tabular-nums">
                      {sc.start_seconds.toFixed(1)}s–{sc.end_seconds.toFixed(1)}s · {sc.relevance_score.toFixed(1)}/10
                    </span>
                  </div>
                  <div className="truncate text-[11px] font-medium text-slate-200">
                    {srcAsset?.original_filename || `Video #${sc.media_asset_id}`}
                  </div>
                  <p className="line-clamp-2 text-[11px] text-slate-400">{sc.visual_description}</p>
                </div>
              )
            })}
          </div>
        </section>
      )}

      {/* Step 4: AI Storyboard Editor */}
      {storyboardSlots.length > 0 && (
        <section className="glass-panel space-y-4 rounded-3xl p-5 sm:p-6">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <h2 className="text-base font-bold text-white">
                4. AI Storyboard Sequence ({storyboardSlots.length} clips)
              </h2>
              <p className="text-xs text-slate-400">
                Review AI-selected moments, trim boundaries, adjust framing/captions, or regenerate before rendering.
              </p>
            </div>
            <div className="flex flex-wrap gap-2">
              <button
                type="button"
                disabled={savingStoryboard || isBusy}
                onClick={() => void handleSaveStoryboardEdits()}
                className="inline-flex items-center gap-1.5 rounded-xl border border-slate-700 bg-slate-900 px-3.5 py-2 text-xs font-semibold text-slate-200 hover:bg-slate-800 disabled:opacity-50"
              >
                <Save className="h-3.5 w-3.5" aria-hidden="true" />
                Save Storyboard Edits
              </button>
              <button
                type="button"
                disabled={isBusy}
                onClick={() => void handleGenerateStoryboard()}
                className="inline-flex items-center gap-1.5 rounded-xl border border-indigo-500/40 bg-indigo-500/15 px-3.5 py-2 text-xs font-semibold text-indigo-100 hover:bg-indigo-500/25 disabled:opacity-50"
              >
                <RefreshCw className="h-3.5 w-3.5" aria-hidden="true" />
                Regenerate Storyboard
              </button>
              <button
                type="button"
                disabled={isBusy || (caps !== null && !caps.ffmpeg_available)}
                onClick={() => void handleGenerateFullReel(false)}
                className="inline-flex items-center gap-1.5 rounded-xl bg-emerald-600 px-4 py-2 text-xs font-semibold text-white hover:bg-emerald-500 disabled:opacity-50"
              >
                <Video className="h-3.5 w-3.5" aria-hidden="true" />
                Render Final Video
              </button>
            </div>
          </div>

          <div className="grid gap-3 sm:grid-cols-3">
            <div>
              <label className="mb-1 block text-[11px] text-slate-400">Intro Title Card</label>
              <input
                type="text"
                value={storyboardTitleCard}
                onChange={(e) => setStoryboardTitleCard(e.target.value)}
                className="w-full rounded-xl border border-slate-700 bg-slate-950/75 px-3 py-1.5 text-xs text-white"
              />
            </div>
            <div>
              <label className="mb-1 block text-[11px] text-slate-400">Subtitle</label>
              <input
                type="text"
                value={storyboardSubtitle}
                onChange={(e) => setStoryboardSubtitle(e.target.value)}
                className="w-full rounded-xl border border-slate-700 bg-slate-950/75 px-3 py-1.5 text-xs text-white"
              />
            </div>
            <div>
              <label className="mb-1 block text-[11px] text-slate-400">Outro Title Card</label>
              <input
                type="text"
                value={storyboardOutroCard}
                onChange={(e) => setStoryboardOutroCard(e.target.value)}
                className="w-full rounded-xl border border-slate-700 bg-slate-950/75 px-3 py-1.5 text-xs text-white"
              />
            </div>
          </div>

          {(audioMode === 'narration_only' || audioMode === 'narration_and_music') && !voiceoverAsset && (
            <div>
              <label className="mb-1 block text-[11px] text-slate-300">
                AI Narration Script (Synthesized via Edge TTS on Render)
              </label>
              <textarea
                rows={2}
                value={storyboardNarration}
                onChange={(e) => setStoryboardNarration(e.target.value)}
                className="w-full rounded-xl border border-slate-700 bg-slate-950/75 px-3 py-2 text-xs text-white"
              />
            </div>
          )}

          <div className="space-y-3">
            {storyboardSlots.map((slot, idx) => {
              const srcAsset = assetMap.get(slot.asset_id)
              const maxDur = srcAsset?.duration_seconds || 30
              return (
                <div
                  key={`${slot.asset_id}-${idx}`}
                  className="glass-panel-subtle grid gap-3 rounded-2xl p-3.5 text-xs lg:grid-cols-12 lg:items-center"
                >
                  <div className="flex items-center gap-3 lg:col-span-4">
                    <div className="h-14 w-20 shrink-0 overflow-hidden rounded-lg bg-slate-950">
                      {thumbUrls[slot.asset_id] ? (
                        <img
                          src={thumbUrls[slot.asset_id]}
                          alt={srcAsset?.original_filename || 'Scene clip'}
                          className="h-full w-full object-cover"
                        />
                      ) : (
                        <div className="flex h-full w-full items-center justify-center text-slate-600">
                          <Film className="h-4 w-4" aria-hidden="true" />
                        </div>
                      )}
                    </div>
                    <div className="min-w-0">
                      <div className="truncate font-semibold text-white">
                        #{idx + 1} · {srcAsset?.original_filename || `Video #${slot.asset_id}`}
                      </div>
                      <span className="inline-block rounded bg-indigo-500/20 px-1.5 py-0.5 text-[10px] font-medium text-indigo-200">
                        {slot.narrative_role.replace(/_/g, ' ')}
                      </span>
                    </div>
                  </div>

                  <div className="grid grid-cols-2 gap-2 sm:grid-cols-4 lg:col-span-6">
                    <div>
                      <label className="block text-[10px] text-slate-400">Start (s)</label>
                      <input
                        type="number"
                        step="0.2"
                        min={0}
                        max={Math.max(0, slot.end_seconds - 0.5)}
                        value={slot.start_seconds}
                        onChange={(e) => {
                          const v = Number(e.target.value)
                          setStoryboardSlots((prev) =>
                            prev.map((s, i) => (i === idx ? { ...s, start_seconds: v } : s))
                          )
                        }}
                        className="w-full rounded-lg border border-slate-700 bg-slate-950 px-2 py-1 font-mono text-xs text-white"
                      />
                    </div>
                    <div>
                      <label className="block text-[10px] text-slate-400">End (s)</label>
                      <input
                        type="number"
                        step="0.2"
                        min={slot.start_seconds + 0.5}
                        max={maxDur}
                        value={slot.end_seconds}
                        onChange={(e) => {
                          const v = Number(e.target.value)
                          setStoryboardSlots((prev) =>
                            prev.map((s, i) => (i === idx ? { ...s, end_seconds: v } : s))
                          )
                        }}
                        className="w-full rounded-lg border border-slate-700 bg-slate-950 px-2 py-1 font-mono text-xs text-white"
                      />
                    </div>
                    <div>
                      <label className="block text-[10px] text-slate-400">Transition</label>
                      <select
                        value={slot.transition}
                        disabled={idx === 0}
                        onChange={(e) => {
                          const v = e.target.value as 'crossfade' | 'none'
                          setStoryboardSlots((prev) =>
                            prev.map((s, i) => (i === idx ? { ...s, transition: v } : s))
                          )
                        }}
                        className="w-full rounded-lg border border-slate-700 bg-slate-950 px-2 py-1 text-xs text-white"
                      >
                        <option value="crossfade">Crossfade</option>
                        <option value="none">Hard Cut</option>
                      </select>
                    </div>
                    <div>
                      <label className="block text-[10px] text-slate-400">Framing</label>
                      <select
                        value={slot.crop_mode}
                        onChange={(e) => {
                          const v = e.target.value as 'crop' | 'fit_blur'
                          setStoryboardSlots((prev) =>
                            prev.map((s, i) => (i === idx ? { ...s, crop_mode: v } : s))
                          )
                        }}
                        className="w-full rounded-lg border border-slate-700 bg-slate-950 px-2 py-1 text-xs text-white"
                      >
                        <option value="crop">Fill Crop</option>
                        <option value="fit_blur">Fit Blur (Screen/Demo)</option>
                      </select>
                    </div>
                    <div className="col-span-2 sm:col-span-4">
                      <input
                        type="text"
                        value={slot.caption}
                        placeholder="Overlay caption…"
                        onChange={(e) => {
                          const v = e.target.value
                          setStoryboardSlots((prev) =>
                            prev.map((s, i) => (i === idx ? { ...s, caption: v } : s))
                          )
                        }}
                        className="w-full rounded-lg border border-slate-700 bg-slate-950 px-2.5 py-1 text-xs text-slate-200"
                      />
                    </div>
                  </div>

                  <div className="flex items-center justify-end gap-1 lg:col-span-2">
                    <button
                      type="button"
                      onClick={() =>
                        setPreviewSlot({
                          label: `#${idx + 1} · ${srcAsset?.original_filename || `Video #${slot.asset_id}`}`,
                          assetId: slot.asset_id,
                          start: slot.start_seconds,
                        })
                      }
                      aria-label={`Preview storyboard clip ${idx + 1}`}
                      className="rounded-lg border border-slate-700 p-1.5 text-slate-300 hover:bg-slate-800"
                    >
                      <Play className="h-3.5 w-3.5" aria-hidden="true" />
                    </button>
                    <button
                      type="button"
                      disabled={idx === 0}
                      onClick={() => moveSlot(idx, -1)}
                      aria-label={`Move storyboard clip ${idx + 1} up`}
                      className="rounded-lg border border-slate-700 p-1.5 text-slate-300 hover:bg-slate-800 disabled:opacity-40"
                    >
                      <ArrowUp className="h-3.5 w-3.5" aria-hidden="true" />
                    </button>
                    <button
                      type="button"
                      disabled={idx === storyboardSlots.length - 1}
                      onClick={() => moveSlot(idx, 1)}
                      aria-label={`Move storyboard clip ${idx + 1} down`}
                      className="rounded-lg border border-slate-700 p-1.5 text-slate-300 hover:bg-slate-800 disabled:opacity-40"
                    >
                      <ArrowDown className="h-3.5 w-3.5" aria-hidden="true" />
                    </button>
                    <button
                      type="button"
                      onClick={() => removeSlot(idx)}
                      aria-label={`Remove storyboard clip ${idx + 1}`}
                      className="rounded-lg border border-rose-500/35 p-1.5 text-rose-300 hover:bg-rose-500/15"
                    >
                      <Trash2 className="h-3.5 w-3.5" aria-hidden="true" />
                    </button>
                  </div>
                </div>
              )
            })}
          </div>
        </section>
      )}

      {/* Step 5: Final Rendered Event Video Preview & Export */}
      {activeProject?.output_ready && (
        <section className="glass-panel space-y-4 rounded-3xl border border-emerald-500/35 p-5 sm:p-6">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <h2 className="flex items-center gap-2 text-base font-bold text-emerald-300">
                <CheckCircle2 className="h-4 w-4" aria-hidden="true" />
                Final Event Highlight Reel Ready
              </h2>
              <p className="mt-0.5 flex flex-wrap items-center gap-2 text-xs text-slate-400 tabular-nums">
                <span>{activeProject.aspect_ratio}</span>
                <span>·</span>
                <span>{activeProject.output_duration_seconds.toFixed(1)}s</span>
                <span>·</span>
                <span>{formatBytes(activeProject.output_size_bytes)}</span>
                <span>·</span>
                <span className="inline-flex items-center gap-1 text-slate-300">
                  {activeProject.audio_mode === 'silent' ? (
                    <VolumeX className="h-3.5 w-3.5 text-slate-400" aria-hidden="true" />
                  ) : (
                    <Volume2 className="h-3.5 w-3.5 text-indigo-300" aria-hidden="true" />
                  )}
                  {activeProject.audio_mode.replace(/_/g, ' ')}
                </span>
              </p>
            </div>

            <div className="flex flex-wrap items-center gap-2">
              <button
                type="button"
                onClick={() => void handleGenerateFullReel(false)}
                disabled={isBusy}
                className="inline-flex items-center gap-1.5 rounded-xl border border-slate-700 bg-slate-900 px-3.5 py-2 text-xs font-semibold text-slate-200 hover:bg-slate-800"
              >
                <RefreshCw className="h-3.5 w-3.5" aria-hidden="true" />
                Regenerate
              </button>
              {activeProject.subtitle_ready && (
                <button
                  type="button"
                  onClick={() => void handleDownloadSRT()}
                  className="inline-flex items-center gap-1.5 rounded-xl border border-indigo-500/40 bg-indigo-500/15 px-3.5 py-2 text-xs font-semibold text-indigo-100 hover:bg-indigo-500/25"
                >
                  <FileText className="h-3.5 w-3.5" aria-hidden="true" />
                  Download SRT
                </button>
              )}
              <button
                type="button"
                onClick={() => void handleDownloadMP4()}
                className="inline-flex items-center gap-1.5 rounded-xl bg-emerald-600 px-4 py-2 text-xs font-semibold text-white hover:bg-emerald-500"
              >
                <Download className="h-3.5 w-3.5" aria-hidden="true" />
                Download Final MP4
              </button>
            </div>
          </div>

          {loadingPlayer ? (
            <div className="flex items-center gap-2 py-8 text-xs text-slate-400">
              <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
              Loading final event highlight reel…
            </div>
          ) : finalVideoUrl ? (
            <video
              controls
              src={finalVideoUrl}
              className="mx-auto max-h-[480px] w-full rounded-xl bg-black"
            />
          ) : null}
        </section>
      )}

      {/* Scene Clip Preview Modal */}
      {previewSlot && (
        <div
          role="dialog"
          aria-modal="true"
          aria-label="Scene clip preview"
          className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/80 p-4 backdrop-blur-xs"
        >
          <div className="glass-panel w-full max-w-2xl space-y-3 rounded-3xl p-5">
            <div className="flex items-center justify-between gap-2">
              <div className="truncate text-sm font-semibold text-white">{previewSlot.label}</div>
              <button
                type="button"
                aria-label="Close clip preview"
                onClick={() => setPreviewSlot(null)}
                className="rounded-lg p-1 text-slate-400 hover:bg-slate-800 hover:text-white"
              >
                <X className="h-5 w-5" aria-hidden="true" />
              </button>
            </div>
            {previewBlobUrl ? (
              <video
                controls
                autoPlay
                src={`${previewBlobUrl}#t=${previewSlot.start}`}
                className="max-h-[400px] w-full rounded-xl bg-black"
              />
            ) : (
              <div className="flex items-center gap-2 py-8 text-xs text-slate-400">
                <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
                Loading scene clip…
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  )
}

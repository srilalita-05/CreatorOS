import { useCallback, useEffect, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { AlertCircle, CalendarDays, Download, Film, Scissors, Sparkles, Upload, Video } from 'lucide-react'
import { EventReelStudio } from '../components/EventReelStudio'
import { VideoProducerStudio } from '../components/VideoProducerStudio'
import { useToast } from '../contexts/ToastContext'
import { apiClient, downloadAuthorizedFile, extractApiError } from '../services/api'
import type { UploadedVideoItem, VideoClipItem } from '../types/api'

interface Capabilities {
  ffmpeg_available: boolean
  groq_whisper_configured: boolean
  whisper_model: string
  max_upload_mb: number
  transcript_workflow_available: boolean
}

export function VideoPage() {
  const { showToast } = useToast()
  const [searchParams, setSearchParams] = useSearchParams()
  const contentIdParam = searchParams.get('contentId')
  const parsedContentId = contentIdParam ? Number(contentIdParam) : null
  const initialContentId = parsedContentId && !Number.isNaN(parsedContentId) ? parsedContentId : null
  const rawTab = searchParams.get('tab')
  const activeTab: 'event' | 'producer' | 'repurpose' =
    rawTab === 'event' ? 'event' : rawTab === 'repurpose' ? 'repurpose' : 'producer'

  const setTab = (tab: 'event' | 'producer' | 'repurpose') => {
    const next = new URLSearchParams(searchParams)
    next.set('tab', tab)
    setSearchParams(next, { replace: true })
  }

  const [caps, setCaps] = useState<Capabilities | null>(null)
  const [videos, setVideos] = useState<UploadedVideoItem[]>([])
  const [selectedVideo, setSelectedVideo] = useState<UploadedVideoItem | null>(null)

  // Upload state
  const [uploadTitle, setUploadTitle] = useState('')
  const [uploadFile, setUploadFile] = useState<File | null>(null)
  const [uploadProgress, setUploadProgress] = useState(0)
  const [uploading, setUploading] = useState(false)

  // Transcript import state (works seamlessly even without FFmpeg)
  const [trTitle, setTrTitle] = useState('Campus AI Workshop Breakdown')
  const [trRaw, setTrRaw] = useState(
    '0|15|Most students spend hours rereading slides before exams instead of practicing recall.\n' +
      '15|42|Here is a simple 3-step AI prompt that converts your chapter PDF into 10 viva questions.\n' +
      '42|68|Always verify answers against your textbook and ask for one real-world analogy.'
  )
  const [importing, setImporting] = useState(false)
  const [analyzing, setAnalyzing] = useState(false)
  const [allowFallback, setAllowFallback] = useState(true)

  const loadAll = useCallback(async () => {
    try {
      const [cRes, vRes] = await Promise.all([
        apiClient.get<Capabilities>('/video/capabilities'),
        apiClient.get<UploadedVideoItem[]>('/video'),
      ])
      setCaps(cRes.data)
      setVideos(vRes.data)
      if (vRes.data.length > 0) {
        setSelectedVideo((prev) =>
          prev ? vRes.data.find((v) => v.id === prev.id) || vRes.data[0] : vRes.data[0]
        )
      }
    } catch (err) {
      showToast(extractApiError(err, 'Failed to load Video Studio'), 'error')
    }
  }, [showToast])

  useEffect(() => {
    void loadAll()
  }, [loadAll])

  const handleUpload = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!uploadFile) {
      showToast('Select a video or audio file first.', 'error')
      return
    }
    setUploading(true)
    setUploadProgress(0)
    const form = new FormData()
    form.append('title', uploadTitle.trim() || uploadFile.name)
    form.append('language', 'en')
    form.append('file', uploadFile)
    try {
      const res = await apiClient.post<UploadedVideoItem>('/video/upload', form, {
        headers: { 'Content-Type': 'multipart/form-data' },
        onUploadProgress: (evt) => {
          if (evt.total) {
            setUploadProgress(Math.round((evt.loaded / evt.total) * 100))
          }
        },
      })
      setVideos((prev) => [res.data, ...prev])
      setSelectedVideo(res.data)
      showToast(`Uploaded: ${res.data.pipeline_notes}`, 'info')
    } catch (err) {
      showToast(extractApiError(err, 'Upload failed'), 'error')
    } finally {
      setUploading(false)
    }
  }

  const handleImportTranscript = async (e: React.FormEvent) => {
    e.preventDefault()
    const segments = trRaw
      .split('\n')
      .map((line) => line.trim())
      .filter(Boolean)
      .map((line) => {
        const [s, en, ...rest] = line.split('|')
        return {
          start: Number(s),
          end: Number(en),
          text: rest.join('|').trim(),
        }
      })
      .filter((seg) => !Number.isNaN(seg.start) && !Number.isNaN(seg.end) && seg.end > seg.start && seg.text)

    if (segments.length === 0) {
      showToast('Format lines as start|end|text (e.g. 0|15|Opening line).', 'error')
      return
    }

    setImporting(true)
    try {
      const res = await apiClient.post<UploadedVideoItem>('/video/transcript-import', {
        title: trTitle.trim() || 'Imported Transcript',
        language: 'en',
        segments,
      })
      setVideos((prev) => [res.data, ...prev])
      setSelectedVideo(res.data)
      showToast('Timestamped transcript ready for Video Intelligence analysis.', 'success')
    } catch (err) {
      showToast(extractApiError(err, 'Transcript import failed'), 'error')
    } finally {
      setImporting(false)
    }
  }

  const handleAnalyze = async () => {
    if (!selectedVideo) return
    setAnalyzing(true)
    try {
      const res = await apiClient.post<UploadedVideoItem>(`/video/${selectedVideo.id}/analyze`, {
        allow_preview_fallback: allowFallback,
      })
      setSelectedVideo(res.data)
      setVideos((prev) => prev.map((v) => (v.id === res.data.id ? res.data : v)))
      showToast(`Identified ${res.data.clips.length} transcript-grounded clips!`, 'success')
    } catch (err) {
      showToast(extractApiError(err, 'Analysis failed'), 'error')
    } finally {
      setAnalyzing(false)
    }
  }

  const handleUpdateClip = async (clip: VideoClipItem, start: number, end: number) => {
    try {
      const res = await apiClient.patch<VideoClipItem>(`/video/clips/${clip.id}`, {
        start_seconds: start,
        end_seconds: end,
      })
      if (selectedVideo) {
        setSelectedVideo({
          ...selectedVideo,
          clips: selectedVideo.clips.map((c) => (c.id === res.data.id ? res.data : c)),
        })
      }
      showToast('Clip timeline boundaries updated.', 'success')
    } catch (err) {
      showToast(extractApiError(err, 'Could not update clip boundaries'), 'error')
    }
  }

  const handleExportClip = async (clipId: number) => {
    try {
      const res = await apiClient.post<VideoClipItem>(`/video/clips/${clipId}/export`)
      if (selectedVideo) {
        setSelectedVideo({
          ...selectedVideo,
          clips: selectedVideo.clips.map((c) => (c.id === res.data.id ? res.data : c)),
        })
      }
      showToast('Clip trimmed via FFmpeg and ready to download!', 'success')
    } catch (err) {
      showToast(extractApiError(err, 'Clip export unavailable'), 'error')
    }
  }

  const handleDownloadClip = async (clipId: number) => {
    try {
      await downloadAuthorizedFile(`/video/clips/${clipId}/download`, `creatoros_clip_${clipId}.mp4`)
    } catch {
      showToast('Exported clip file is not ready for download.', 'error')
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-white sm:text-3xl">Video Intelligence Studio</h1>
          <p className="mt-1 text-sm text-slate-400">
            Produce narrated stock videos from scripts with Edge TTS &amp; Coverr, or repurpose long-form videos into clips.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-3">
          <div className="inline-flex flex-wrap rounded-xl border border-slate-700/80 bg-slate-900/70 p-1 text-xs">
            <button
              type="button"
              onClick={() => setTab('producer')}
              className={`inline-flex items-center gap-1.5 rounded-lg px-3 py-1.5 font-semibold transition-colors ${
                activeTab === 'producer'
                  ? 'bg-indigo-600 text-white'
                  : 'text-slate-300 hover:text-white'
              }`}
            >
              <Video className="h-3.5 w-3.5" aria-hidden="true" />
              AI Video Producer
            </button>
            <button
              type="button"
              onClick={() => setTab('event')}
              className={`inline-flex items-center gap-1.5 rounded-lg px-3 py-1.5 font-semibold transition-colors ${
                activeTab === 'event'
                  ? 'bg-indigo-600 text-white'
                  : 'text-slate-300 hover:text-white'
              }`}
            >
              <CalendarDays className="h-3.5 w-3.5" aria-hidden="true" />
              Event Reel Agent
            </button>
            <button
              type="button"
              onClick={() => setTab('repurpose')}
              className={`inline-flex items-center gap-1.5 rounded-lg px-3 py-1.5 font-semibold transition-colors ${
                activeTab === 'repurpose'
                  ? 'bg-indigo-600 text-white'
                  : 'text-slate-300 hover:text-white'
              }`}
            >
              <Scissors className="h-3.5 w-3.5" aria-hidden="true" />
              Repurpose Video
            </button>
          </div>

          {activeTab === 'repurpose' && (
            <label className="flex cursor-pointer items-center gap-2 text-xs text-slate-300">
              <input
                type="checkbox"
                checked={allowFallback}
                onChange={(e) => setAllowFallback(e.target.checked)}
                className="accent-indigo-500"
              />
              Offline preview fallback
            </label>
          )}
        </div>
      </div>

      {activeTab === 'producer' ? (
        <VideoProducerStudio initialContentId={initialContentId} />
      ) : activeTab === 'event' ? (
        <EventReelStudio />
      ) : (
        <>

      {/* Capability Banner */}
      {caps && (
        <div className="flex flex-wrap items-center gap-2 text-xs text-slate-400">
          <AlertCircle className="h-4 w-4 shrink-0 text-indigo-400" aria-hidden="true" />
          <span>Clip trimming: <strong className="text-slate-200">{caps.ffmpeg_available ? 'Ready' : 'Transcript mode'}</strong></span>
          <span aria-hidden="true">·</span>
          <span>Transcription: <strong className="text-slate-200">{caps.groq_whisper_configured ? 'Ready' : 'Not configured'}</strong></span>
          <span aria-hidden="true">·</span>
          <span>Max upload: <strong className="text-slate-200">{caps.max_upload_mb} MB</strong></span>
        </div>
      )}

      {/* Upload + Transcript Import */}
      <section className="grid gap-6 lg:grid-cols-2">
        <form onSubmit={handleUpload} className="glass-panel space-y-4 rounded-3xl p-6">
          <h2 className="flex items-center gap-2 text-base font-semibold text-white">
            <Upload className="h-4 w-4 text-blue-400" aria-hidden="true" />
            Upload Video / Audio File
          </h2>
          <input
            type="text"
            value={uploadTitle}
            onChange={(e) => setUploadTitle(e.target.value)}
            placeholder="Video title"
            className="w-full rounded-xl border border-slate-700 bg-slate-950/75 px-3.5 py-2 text-sm text-white"
          />
          <input
            type="file"
            accept=".mp4,.mov,.mkv,.webm,.mp3,.wav,.m4a"
            onChange={(e) => setUploadFile(e.target.files?.[0] || null)}
            className="block w-full text-xs text-slate-300 file:mr-3 file:rounded-lg file:border-0 file:bg-indigo-600 file:px-3 file:py-1.5 file:text-xs file:font-semibold file:text-white"
          />
          {uploading && (
            <div className="h-2 w-full overflow-hidden rounded-full bg-slate-800">
              <div
                className="h-full bg-indigo-500 transition-all"
                style={{ width: `${uploadProgress}%` }}
              />
            </div>
          )}
          <button
            type="submit"
            disabled={uploading}
            className="rounded-xl bg-blue-600 px-4 py-2 text-xs font-semibold text-white hover:bg-blue-500 disabled:opacity-60"
          >
            {uploading ? `Uploading (${uploadProgress}%)…` : 'Upload & Process'}
          </button>
        </form>

        <form onSubmit={handleImportTranscript} className="glass-panel space-y-3 rounded-3xl p-6">
          <h2 className="flex items-center gap-2 text-base font-semibold text-white">
            <Film className="h-4 w-4 text-violet-400" aria-hidden="true" />
            Import Timestamped Transcript (start|end|text)
          </h2>
          <input
            type="text"
            value={trTitle}
            onChange={(e) => setTrTitle(e.target.value)}
            placeholder="Session title"
            className="w-full rounded-xl border border-slate-700 bg-slate-950/75 px-3.5 py-2 text-sm text-white"
          />
          <textarea
            rows={4}
            value={trRaw}
            onChange={(e) => setTrRaw(e.target.value)}
            className="w-full rounded-xl border border-slate-700 bg-slate-950/75 px-3 py-2 font-mono text-xs text-slate-200"
          />
          <button
            type="submit"
            disabled={importing}
            className="rounded-xl bg-violet-600 px-4 py-2 text-xs font-semibold text-white hover:bg-violet-500 disabled:opacity-60"
          >
            {importing ? 'Importing…' : 'Create Timestamped Session'}
          </button>
        </form>
      </section>

      {/* Video Selector & Timeline Workspace */}
      {videos.length > 0 && (
        <section className="grid gap-6 lg:grid-cols-3">
          <div className="glass-panel space-y-3 rounded-2xl p-5">
            <h2 className="text-sm font-semibold text-white">Uploaded Videos &amp; Transcripts</h2>
            <div className="space-y-2">
              {videos.map((v) => (
                <button
                  key={v.id}
                  type="button"
                  onClick={() => setSelectedVideo(v)}
                  className={`w-full rounded-xl border p-3 text-left text-xs ${
                    selectedVideo?.id === v.id
                      ? 'border-indigo-500/60 bg-indigo-500/15 text-white'
                      : 'border-slate-800 bg-slate-900/60 text-slate-300'
                  }`}
                >
                  <div className="truncate font-semibold">{v.title}</div>
                  <div className="mt-0.5 text-[11px] text-slate-400">
                    {v.processing_status} · {v.duration_seconds.toFixed(1)}s · {v.clips.length} clips
                  </div>
                </button>
              ))}
            </div>
          </div>

          {selectedVideo && (
            <div className="glass-panel space-y-5 rounded-3xl p-6 lg:col-span-2">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <div>
                  <h2 className="text-lg font-bold text-white">{selectedVideo.title}</h2>
                  <p className="text-xs text-slate-400">{selectedVideo.pipeline_notes}</p>
                </div>
                {selectedVideo.transcript && (
                  <button
                    type="button"
                    onClick={handleAnalyze}
                    disabled={analyzing}
                    className="inline-flex items-center gap-2 rounded-xl bg-gradient-to-r from-indigo-600 to-violet-600 px-4 py-2 text-xs font-semibold text-white hover:opacity-95 disabled:opacity-60"
                  >
                    <Sparkles className="h-3.5 w-3.5" aria-hidden="true" />
                    {analyzing ? 'Analyzing Transcript…' : 'Identify Clip Opportunities'}
                  </button>
                )}
              </div>

              {selectedVideo.transcript && (
                <div className="space-y-2">
                  <div className="text-xs font-semibold text-indigo-300">
                    Timestamped Transcript ({selectedVideo.transcript.transcription_source})
                  </div>
                  <div className="max-h-44 space-y-1.5 overflow-y-auto rounded-xl border border-slate-800 bg-slate-950/70 p-3 text-xs">
                    {selectedVideo.transcript.segments_json.map((seg, i) => (
                      <div key={i} className="flex gap-2">
                        <span className="shrink-0 font-mono text-[11px] text-blue-400 tabular-nums">
                          [{seg.start.toFixed(1)}s–{seg.end.toFixed(1)}s]
                        </span>
                        <span className="text-slate-300">{seg.text}</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Editable Clip Timeline Cards */}
              <div className="space-y-3">
                <div className="flex items-center gap-2 text-xs font-semibold text-white">
                  <Scissors className="h-4 w-4 text-emerald-400" aria-hidden="true" />
                  Repurposing Clips &amp; Editable Timeline ({selectedVideo.clips.length})
                </div>
                {selectedVideo.clips.length === 0 ? (
                  <p className="text-xs text-slate-400">
                    Run &ldquo;Identify Clip Opportunities&rdquo; above to extract grounded short-form moments.
                  </p>
                ) : (
                  selectedVideo.clips.map((clip) => (
                    <ClipEditorCard
                      key={clip.id}
                      clip={clip}
                      maxDuration={selectedVideo.duration_seconds || 120}
                      onUpdate={handleUpdateClip}
                      onExport={handleExportClip}
                      onDownload={handleDownloadClip}
                    />
                  ))
                )}
              </div>
            </div>
          )}
        </section>
      )}
        </>
      )}
    </div>
  )
}

function ClipEditorCard({
  clip,
  maxDuration,
  onUpdate,
  onExport,
  onDownload,
}: {
  clip: VideoClipItem
  maxDuration: number
  onUpdate: (clip: VideoClipItem, start: number, end: number) => Promise<void>
  onExport: (clipId: number) => Promise<void>
  onDownload: (clipId: number) => Promise<void>
}) {
  const [start, setStart] = useState(clip.start_seconds)
  const [end, setEnd] = useState(clip.end_seconds)

  useEffect(() => {
    setStart(clip.start_seconds)
    setEnd(clip.end_seconds)
  }, [clip.start_seconds, clip.end_seconds])

  return (
    <div className="glass-panel-subtle space-y-3 rounded-2xl p-4 text-xs">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="font-semibold text-white">{clip.title}</div>
        <span className="rounded-full bg-indigo-500/20 px-2.5 py-0.5 text-[10px] text-indigo-200">
          {clip.platform} · {clip.export_status}
        </span>
      </div>
      <p className="text-slate-300">Hook: &ldquo;{clip.hook}&rdquo;</p>
      <p className="text-slate-400">Transcript Excerpt: {clip.transcript_excerpt}</p>

      {/* Visual Timeline Bar */}
      <div className="space-y-1.5">
        <div className="h-2.5 w-full overflow-hidden rounded-full bg-slate-800 relative">
          <div
            className="absolute top-0 h-full rounded-full bg-gradient-to-r from-indigo-500 to-blue-400"
            style={{
              left: `${Math.min(95, (start / Math.max(1, maxDuration)) * 100)}%`,
              width: `${Math.max(4, ((end - start) / Math.max(1, maxDuration)) * 100)}%`,
            }}
          />
        </div>
        <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 items-end">
          <div>
            <label className="block text-[11px] text-slate-400">Start (sec)</label>
            <input
              type="number"
              step="0.5"
              min={0}
              max={end - 0.5}
              value={start}
              onChange={(e) => setStart(Number(e.target.value))}
              className="mt-1 w-full rounded-lg border border-slate-700 bg-slate-950 px-2.5 py-1.5 font-mono text-xs text-white"
            />
          </div>
          <div>
            <label className="block text-[11px] text-slate-400">End (sec)</label>
            <input
              type="number"
              step="0.5"
              min={start + 0.5}
              max={maxDuration}
              value={end}
              onChange={(e) => setEnd(Number(e.target.value))}
              className="mt-1 w-full rounded-lg border border-slate-700 bg-slate-950 px-2.5 py-1.5 font-mono text-xs text-white"
            />
          </div>
          <div className="flex flex-wrap gap-2">
            <button
              type="button"
              onClick={() => onUpdate(clip, start, end)}
              className="rounded-lg border border-slate-700 bg-slate-900 px-3 py-1.5 text-[11px] font-semibold text-white hover:bg-slate-800"
            >
              Save Bounds
            </button>
            <button
              type="button"
              onClick={() => onExport(clip.id)}
              className="rounded-lg bg-indigo-600 px-3 py-1.5 text-[11px] font-semibold text-white hover:bg-indigo-500"
            >
              Trim Clip
            </button>
            {clip.download_ready && (
              <button
                type="button"
                onClick={() => onDownload(clip.id)}
                className="inline-flex items-center gap-1 rounded-lg bg-emerald-600 px-3 py-1.5 text-[11px] font-semibold text-white hover:bg-emerald-500"
              >
                <Download className="h-3 w-3" aria-hidden="true" />
                Download
              </button>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}

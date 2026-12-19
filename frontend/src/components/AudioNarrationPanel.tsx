import { useEffect, useMemo, useRef, useState } from 'react'
import { Download, Loader2, Mic, RefreshCw, Sparkles, Volume2 } from 'lucide-react'
import { useToast } from '../contexts/ToastContext'
import {
  apiClient,
  downloadAuthorizedFile,
  extractApiError,
  fetchAuthorizedBlobUrl,
} from '../services/api'
import type { GeneratedAudioItem, TTSVoiceInfo } from '../types/api'

interface AudioNarrationPanelProps {
  contentItemId?: number | null
  initialTitle?: string
  initialText?: string
  preferredLanguageHint?: string
  activeAudio?: GeneratedAudioItem | null
  savedAudios?: GeneratedAudioItem[]
  onAudioReady?: (audio: GeneratedAudioItem) => void
  onSelectSavedAudio?: (audio: GeneratedAudioItem) => void
  onTextChange?: (text: string) => void
  compact?: boolean
}

function formatRate(val: number): string {
  return val >= 0 ? `+${val}%` : `${val}%`
}

function formatBytes(bytes: number): string {
  if (bytes < 1024) return `${bytes}\u00a0B`
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)}\u00a0KB`
  return `${(bytes / (1024 * 1024)).toFixed(2)}\u00a0MB`
}

export function AudioNarrationPanel({
  contentItemId = null,
  initialTitle = '',
  initialText = '',
  preferredLanguageHint = '',
  activeAudio = null,
  savedAudios = [],
  onAudioReady,
  onSelectSavedAudio,
  onTextChange,
  compact = false,
}: AudioNarrationPanelProps) {
  const { showToast } = useToast()

  const [voices, setVoices] = useState<TTSVoiceInfo[]>([])
  const [voicesLoading, setVoicesLoading] = useState(true)
  const [selectedLocale, setSelectedLocale] = useState('en-US')
  const [selectedVoice, setSelectedVoice] = useState('en-US-AriaNeural')
  const [ratePercent, setRatePercent] = useState(0)

  const [title, setTitle] = useState(initialTitle)
  const [text, setText] = useState(initialText)
  const [currentAudio, setCurrentAudio] = useState<GeneratedAudioItem | null>(activeAudio)

  const [generating, setGenerating] = useState(false)
  const [regenerating, setRegenerating] = useState(false)
  const [audioBlobUrl, setAudioBlobUrl] = useState<string | null>(null)
  const [loadingPlayer, setLoadingPlayer] = useState(false)

  const blobUrlRef = useRef<string | null>(null)

  useEffect(() => {
    setTitle(initialTitle)
  }, [initialTitle])

  useEffect(() => {
    setText(initialText)
  }, [initialText])

  useEffect(() => {
    setCurrentAudio(activeAudio)
  }, [activeAudio])

  useEffect(() => {
    let cancelled = false
    async function loadVoices() {
      setVoicesLoading(true)
      try {
        const res = await apiClient.get<TTSVoiceInfo[]>('/audio/voices')
        if (cancelled) return
        setVoices(res.data)
        if (res.data.length > 0 && !currentAudio) {
          const hint = preferredLanguageHint.toLowerCase()
          let targetLocale = 'en-US'
          if (hint.includes('telugu') && res.data.some((v) => v.locale === 'te-IN')) {
            targetLocale = hint.includes('english') ? 'en-IN' : 'te-IN'
          } else if (hint.includes('hindi') && res.data.some((v) => v.locale === 'hi-IN')) {
            targetLocale = 'hi-IN'
          } else if (hint.includes('spanish') && res.data.some((v) => v.locale.startsWith('es-'))) {
            targetLocale = res.data.find((v) => v.locale.startsWith('es-'))?.locale || 'en-US'
          }
          const matchingVoice =
            res.data.find((v) => v.locale === targetLocale && v.short_name.includes('Aria')) ||
            res.data.find((v) => v.locale === targetLocale) ||
            res.data[0]
          setSelectedLocale(matchingVoice.locale)
          setSelectedVoice(matchingVoice.short_name)
        }
      } catch (err) {
        if (!cancelled) {
          showToast(extractApiError(err, 'Could not load Microsoft Edge TTS voices'), 'error')
        }
      } finally {
        if (!cancelled) setVoicesLoading(false)
      }
    }
    void loadVoices()
    return () => {
      cancelled = true
    }
  }, [preferredLanguageHint, showToast])

  // Sync voice selector when selecting an existing audio item
  useEffect(() => {
    if (!currentAudio || voices.length === 0) return
    const found = voices.find((v) => v.short_name === currentAudio.voice)
    if (found) {
      setSelectedLocale(found.locale)
      setSelectedVoice(found.short_name)
    }
    const parsedRate = Number.parseInt(currentAudio.rate.replace('%', ''), 10)
    if (!Number.isNaN(parsedRate)) setRatePercent(parsedRate)
  }, [currentAudio, voices])

  // Load authenticated audio blob for preview player whenever audio id or updated_at changes
  useEffect(() => {
    let cancelled = false
    async function loadAudioBlob() {
      if (blobUrlRef.current) {
        URL.revokeObjectURL(blobUrlRef.current)
        blobUrlRef.current = null
      }
      setAudioBlobUrl(null)
      if (!currentAudio || !currentAudio.audio_ready) return

      setLoadingPlayer(true)
      try {
        const objUrl = await fetchAuthorizedBlobUrl(`/audio/${currentAudio.id}/file`)
        if (cancelled) {
          URL.revokeObjectURL(objUrl)
          return
        }
        blobUrlRef.current = objUrl
        setAudioBlobUrl(objUrl)
      } catch (err) {
        if (!cancelled) {
          showToast(extractApiError(err, 'Unable to load audio preview'), 'error')
        }
      } finally {
        if (!cancelled) setLoadingPlayer(false)
      }
    }
    void loadAudioBlob()
    return () => {
      cancelled = true
      if (blobUrlRef.current) {
        URL.revokeObjectURL(blobUrlRef.current)
        blobUrlRef.current = null
      }
    }
  }, [currentAudio?.id, currentAudio?.updated_at, currentAudio?.audio_ready, showToast])

  const localeOptions = useMemo(() => {
    const map = new Map<string, string>()
    for (const v of voices) {
      if (!map.has(v.locale)) {
        map.set(v.locale, v.language)
      }
    }
    return Array.from(map.entries()).sort((a, b) => a[1].localeCompare(b[1]))
  }, [voices])

  const filteredVoices = useMemo(() => {
    if (!selectedLocale) return voices
    return voices.filter((v) => v.locale === selectedLocale)
  }, [voices, selectedLocale])

  const handleLocaleChange = (newLocale: string) => {
    setSelectedLocale(newLocale)
    const first = voices.find((v) => v.locale === newLocale) || voices[0]
    if (first) setSelectedVoice(first.short_name)
  }

  const handleGenerateNew = async () => {
    const cleanText = text.trim()
    if (!cleanText) {
      showToast('Enter or load narration text before generating audio.', 'error')
      return
    }
    setGenerating(true)
    try {
      const res = await apiClient.post<GeneratedAudioItem>('/audio/generate', {
        title: title.trim() || undefined,
        content_item_id: contentItemId || undefined,
        text: cleanText,
        voice: selectedVoice,
        rate: formatRate(ratePercent),
        pitch: '+0Hz',
      })
      setCurrentAudio(res.data)
      onAudioReady?.(res.data)
      showToast(`MP3 narration generated (${res.data.duration_seconds.toFixed(1)}s).`, 'success')
    } catch (err) {
      showToast(extractApiError(err, 'Audio generation failed'), 'error')
    } finally {
      setGenerating(false)
    }
  }

  const handleRegenerateCurrent = async () => {
    if (!currentAudio) {
      await handleGenerateNew()
      return
    }
    const cleanText = text.trim()
    if (!cleanText) {
      showToast('Narration text cannot be empty.', 'error')
      return
    }
    setRegenerating(true)
    try {
      const res = await apiClient.post<GeneratedAudioItem>(`/audio/${currentAudio.id}/regenerate`, {
        title: title.trim() || undefined,
        text: cleanText,
        voice: selectedVoice,
        rate: formatRate(ratePercent),
        pitch: '+0Hz',
      })
      setCurrentAudio(res.data)
      onAudioReady?.(res.data)
      showToast('Narration regenerated with updated script/voice!', 'success')
    } catch (err) {
      showToast(extractApiError(err, 'Audio regeneration failed'), 'error')
    } finally {
      setRegenerating(false)
    }
  }

  const handleDownload = async () => {
    if (!currentAudio) return
    try {
      const safeName = `${(currentAudio.title || 'creatoros_narration').replace(/[^A-Za-z0-9_-]+/g, '_').slice(0, 48)}.mp3`
      await downloadAuthorizedFile(`/audio/${currentAudio.id}/file?download=true`, safeName)
    } catch (err) {
      showToast(extractApiError(err, 'Audio download failed'), 'error')
    }
  }

  return (
    <div className="glass-panel-subtle space-y-4 rounded-2xl p-4 sm:p-5">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-2">
          <div className="flex h-8 w-8 items-center justify-center rounded-xl bg-indigo-500/20 text-indigo-300">
            <Mic className="h-4 w-4" aria-hidden="true" />
          </div>
          <div>
            <h3 className="text-sm font-semibold text-white">Edge TTS Voiceover Studio</h3>
            <p className="text-[11px] text-slate-400">
              Natural neural speech in MP3 format — edit text, switch voices, preview &amp; download.
            </p>
          </div>
        </div>
        {currentAudio && (
          <span className="rounded-full border border-emerald-500/35 bg-emerald-500/15 px-2.5 py-0.5 text-[11px] font-medium text-emerald-200 tabular-nums">
            MP3 Ready · {currentAudio.duration_seconds.toFixed(1)}s · {formatBytes(currentAudio.size_bytes)}
          </span>
        )}
      </div>

      {!compact && savedAudios.length > 0 && (
        <div>
          <label htmlFor="saved-audio-select" className="mb-1 block text-[11px] font-medium text-slate-300">
            Previously Generated Narrations
          </label>
          <select
            id="saved-audio-select"
            value={currentAudio?.id ?? ''}
            onChange={(e) => {
              const id = Number(e.target.value)
              const found = savedAudios.find((a) => a.id === id)
              if (found) {
                setCurrentAudio(found)
                setTitle(found.title)
                setText(found.source_text)
                onTextChange?.(found.source_text)
                onSelectSavedAudio?.(found)
              }
            }}
            className="w-full rounded-xl border border-slate-700 bg-slate-950/75 px-3 py-2 text-xs text-white focus-visible:ring-2 focus-visible:ring-indigo-400"
          >
            <option value="">— Create new or select existing narration —</option>
            {savedAudios.map((a) => (
              <option key={a.id} value={a.id}>
                {a.title} ({a.voice} · {a.duration_seconds.toFixed(1)}s)
              </option>
            ))}
          </select>
        </div>
      )}

      <div className="grid gap-3 sm:grid-cols-3">
        <div>
          <label htmlFor="tts-language" className="mb-1 block text-[11px] font-medium text-slate-300">
            Language / Locale
          </label>
          <select
            id="tts-language"
            disabled={voicesLoading}
            value={selectedLocale}
            onChange={(e) => handleLocaleChange(e.target.value)}
            className="w-full rounded-xl border border-slate-700 bg-slate-950/75 px-3 py-2 text-xs text-white focus-visible:ring-2 focus-visible:ring-indigo-400"
          >
            {localeOptions.length === 0 ? (
              <option value="en-US">English (United States)</option>
            ) : (
              localeOptions.map(([loc, lang]) => (
                <option key={loc} value={loc}>
                  {lang} ({loc})
                </option>
              ))
            )}
          </select>
        </div>

        <div>
          <label htmlFor="tts-voice" className="mb-1 block text-[11px] font-medium text-slate-300">
            Neural Voice ({filteredVoices.length})
          </label>
          <select
            id="tts-voice"
            disabled={voicesLoading}
            value={selectedVoice}
            onChange={(e) => setSelectedVoice(e.target.value)}
            className="w-full rounded-xl border border-slate-700 bg-slate-950/75 px-3 py-2 text-xs text-white focus-visible:ring-2 focus-visible:ring-indigo-400"
          >
            {filteredVoices.length === 0 ? (
              <option value="en-US-AriaNeural">Aria (Female · en-US)</option>
            ) : (
              filteredVoices.map((v) => (
                <option key={v.short_name} value={v.short_name}>
                  {v.short_name} · {v.gender}
                  {v.personalities.length > 0 ? ` (${v.personalities.slice(0, 2).join(', ')})` : ''}
                </option>
              ))
            )}
          </select>
        </div>

        <div>
          <label htmlFor="tts-rate" className="mb-1 flex justify-between text-[11px] font-medium text-slate-300">
            <span>Speech Speed</span>
            <span className="font-mono text-indigo-300 tabular-nums">{formatRate(ratePercent)}</span>
          </label>
          <input
            id="tts-rate"
            type="range"
            min={-30}
            max={40}
            step={5}
            value={ratePercent}
            onChange={(e) => setRatePercent(Number(e.target.value))}
            className="mt-2 w-full accent-indigo-500"
          />
        </div>
      </div>

      {!compact && (
        <div>
          <label htmlFor="tts-title" className="mb-1 block text-[11px] font-medium text-slate-300">
            Audio Track Label
          </label>
          <input
            id="tts-title"
            type="text"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            placeholder="e.g. Lab Viva Reel Narration"
            className="w-full rounded-xl border border-slate-700 bg-slate-950/75 px-3 py-2 text-xs text-white focus-visible:ring-2 focus-visible:ring-indigo-400"
          />
        </div>
      )}

      <div>
        <div className="mb-1 flex items-center justify-between text-[11px]">
          <label htmlFor="tts-script-text" className="font-medium text-slate-300">
            Narration Script Text (editable)
          </label>
          <span className="font-mono text-slate-400 tabular-nums">{text.length} chars</span>
        </div>
        <textarea
          id="tts-script-text"
          rows={compact ? 4 : 5}
          value={text}
          onChange={(e) => {
            setText(e.target.value)
            onTextChange?.(e.target.value)
          }}
          placeholder="Enter or edit your narration script here before generating speech…"
          className="w-full rounded-xl border border-slate-700 bg-slate-950/75 px-3.5 py-2.5 text-xs leading-relaxed text-slate-100 placeholder:text-slate-500 focus-visible:ring-2 focus-visible:ring-indigo-400"
        />
      </div>

      <div className="flex flex-wrap items-center gap-2.5">
        <button
          type="button"
          onClick={handleGenerateNew}
          disabled={generating || regenerating}
          className="inline-flex items-center gap-1.5 rounded-xl bg-gradient-to-r from-indigo-600 to-violet-600 px-4 py-2 text-xs font-semibold text-white shadow-md shadow-indigo-600/20 hover:opacity-95 disabled:opacity-60 focus-visible:ring-2 focus-visible:ring-indigo-400"
        >
          {generating ? (
            <Loader2 className="h-3.5 w-3.5 animate-spin" aria-hidden="true" />
          ) : (
            <Sparkles className="h-3.5 w-3.5" aria-hidden="true" />
          )}
          {generating ? 'Synthesizing MP3…' : currentAudio ? 'Generate New Audio' : 'Generate Audio (MP3)'}
        </button>

        {currentAudio && (
          <button
            type="button"
            onClick={handleRegenerateCurrent}
            disabled={generating || regenerating}
            className="inline-flex items-center gap-1.5 rounded-xl border border-indigo-500/40 bg-indigo-500/15 px-3.5 py-2 text-xs font-semibold text-indigo-100 hover:bg-indigo-500/25 disabled:opacity-60 focus-visible:ring-2 focus-visible:ring-indigo-400"
          >
            <RefreshCw className={`h-3.5 w-3.5 ${regenerating ? 'animate-spin' : ''}`} aria-hidden="true" />
            {regenerating ? 'Regenerating…' : 'Regenerate Current'}
          </button>
        )}

        {currentAudio?.audio_ready && (
          <button
            type="button"
            onClick={handleDownload}
            className="inline-flex items-center gap-1.5 rounded-xl border border-emerald-500/40 bg-emerald-500/15 px-3.5 py-2 text-xs font-semibold text-emerald-200 hover:bg-emerald-500/25 focus-visible:ring-2 focus-visible:ring-indigo-400"
          >
            <Download className="h-3.5 w-3.5" aria-hidden="true" />
            Download MP3
          </button>
        )}
      </div>

      {currentAudio && (
        <div className="rounded-xl border border-slate-800 bg-slate-950/75 p-3">
          <div className="mb-2 flex items-center justify-between gap-2 text-[11px] text-slate-300">
            <span className="flex items-center gap-1.5 font-medium text-indigo-200">
              <Volume2 className="h-3.5 w-3.5 text-indigo-400" aria-hidden="true" />
              Audio Preview ({currentAudio.voice})
            </span>
            <span className="text-slate-400 tabular-nums">
              {currentAudio.language} · {currentAudio.rate}
            </span>
          </div>
          {loadingPlayer ? (
            <div className="flex items-center gap-2 py-2 text-xs text-slate-400">
              <Loader2 className="h-3.5 w-3.5 animate-spin" aria-hidden="true" />
              Loading MP3 stream…
            </div>
          ) : audioBlobUrl ? (
            <audio controls src={audioBlobUrl} className="h-9 w-full" />
          ) : (
            <p className="text-xs text-slate-400">Audio preview unavailable.</p>
          )}
        </div>
      )}
    </div>
  )
}

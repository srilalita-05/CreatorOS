import '@testing-library/jest-dom/vitest'
import { describe, it, expect, vi, beforeEach } from 'vitest'
import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { ToastProvider } from '../contexts/ToastContext'
import { EventReelStudio } from '../components/EventReelStudio'
import { VideoPage } from '../pages/VideoPage'
import * as apiModule from '../services/api'

vi.mock('../services/api', () => ({
  TOKEN_STORAGE_KEY: 'creatoros_access_token',
  apiClient: {
    get: vi.fn(),
    post: vi.fn(),
    patch: vi.fn(),
    put: vi.fn(),
    delete: vi.fn(),
  },
  extractApiError: (err: unknown, fallback = 'Error') =>
    err instanceof Error ? err.message : fallback,
  fetchAuthorizedBlobUrl: vi.fn().mockResolvedValue('blob:mock-event-url'),
  downloadAuthorizedFile: vi.fn().mockResolvedValue(undefined),
}))

function buildSampleProject(overrides: Partial<Record<string, unknown>> = {}) {
  return {
    id: 10,
    event_name: 'Microsoft Hackathon 2026',
    event_description: 'Campus AI developer hackathon',
    event_date: '2026-12-19',
    event_location: 'MSFT Campus',
    organizer: 'Microsoft Reactor',
    highlights: ['Coding', 'Demos'],
    target_duration_seconds: 60,
    aspect_ratio: '9:16',
    style_preset: 'energetic',
    custom_instructions: 'Start with intro, show coding, show demos, end with event name.',
    audio_mode: 'narration_and_music',
    narration_source: 'auto',
    voiceover_asset_id: null,
    music_asset_id: null,
    logo_asset_id: null,
    tts_audio_id: null,
    music_track_key: 'uplifting_tech',
    tts_voice: 'en-US-AriaNeural',
    include_original_audio: false,
    captions_enabled: true,
    include_title_cards: true,
    use_event_logo: true,
    brand_color: '#4F46E5',
    storyboard_edl: {
      title_card_text: 'Microsoft Hackathon 2026',
      title_card_subtitle: 'MSFT Campus',
      outro_card_text: 'Microsoft Hackathon 2026',
      narration_script: 'Welcome to Microsoft Hackathon.',
      timeline_clips: [
        {
          slot_index: 0,
          asset_id: 101,
          scene_id: 1,
          start_seconds: 0.2,
          end_seconds: 3.0,
          narrative_role: 'participants_working',
          visual_note: 'Developers coding',
          transition: 'none',
          crop_mode: 'fit_blur',
          caption: 'Developers building prototypes',
          use_clip_audio: false,
        },
        {
          slot_index: 1,
          asset_id: 102,
          scene_id: 2,
          start_seconds: 0.5,
          end_seconds: 4.0,
          narrative_role: 'project_demo',
          visual_note: 'Stage demo',
          transition: 'crossfade',
          crop_mode: 'crop',
          caption: 'Live AI Demo on Stage',
          use_clip_audio: false,
        },
      ],
    },
    status: 'completed',
    progress_percent: 100,
    progress_stage: 'completed',
    progress_message: 'Event highlight reel rendered.',
    output_ready: true,
    subtitle_ready: true,
    output_duration_seconds: 12.4,
    output_size_bytes: 2048000,
    output_metadata: { width: 1080, height: 1920, has_audio_stream: true },
    error_message: '',
    agent_run_id: 4,
    assets: [
      {
        id: 101,
        event_project_id: 10,
        asset_kind: 'video',
        original_filename: 'coding_demo.mp4',
        mime_type: 'video/mp4',
        size_bytes: 524288,
        duration_seconds: 8.0,
        width: 1280,
        height: 720,
        fps: 30,
        video_codec: 'h264',
        audio_codec: '',
        has_video_stream: true,
        has_audio_stream: false,
        thumbnail_ready: true,
        validation_status: 'valid',
        analysis_status: 'analyzed',
        transcript_text: '',
        analysis_summary: 'Silent laptop IDE coding',
        error_message: '',
        sort_order: 0,
        scenes: [
          {
            id: 1,
            media_asset_id: 101,
            scene_index: 0,
            start_seconds: 0.2,
            end_seconds: 3.0,
            activity_type: 'coding_development',
            visual_description: 'Student writing Python & React code',
            transcript_excerpt: '',
            relevance_score: 9.0,
            has_audible_speech: false,
            recommended_crop_mode: 'fit_blur',
            suggested_caption: 'Developers building prototypes',
            keyframes_count: 2,
            created_at: new Date().toISOString(),
          },
        ],
        created_at: new Date().toISOString(),
        updated_at: new Date().toISOString(),
      },
      {
        id: 102,
        event_project_id: 10,
        asset_kind: 'video',
        original_filename: 'stage_demo.mp4',
        mime_type: 'video/mp4',
        size_bytes: 612000,
        duration_seconds: 9.5,
        width: 1080,
        height: 1920,
        fps: 30,
        video_codec: 'h264',
        audio_codec: 'aac',
        has_video_stream: true,
        has_audio_stream: true,
        thumbnail_ready: true,
        validation_status: 'valid',
        analysis_status: 'analyzed',
        transcript_text: 'Our demo works offline.',
        analysis_summary: 'Presenter demoing prototype',
        error_message: '',
        sort_order: 1,
        scenes: [
          {
            id: 2,
            media_asset_id: 102,
            scene_index: 0,
            start_seconds: 0.5,
            end_seconds: 4.0,
            activity_type: 'project_demo',
            visual_description: 'Live presentation demo on stage',
            transcript_excerpt: 'Our demo works offline.',
            relevance_score: 9.5,
            has_audible_speech: true,
            recommended_crop_mode: 'crop',
            suggested_caption: 'Live AI Demo on Stage',
            keyframes_count: 2,
            created_at: new Date().toISOString(),
          },
        ],
        created_at: new Date().toISOString(),
        updated_at: new Date().toISOString(),
      },
    ],
    latest_job: null,
    created_at: new Date().toISOString(),
    updated_at: new Date().toISOString(),
    ...overrides,
  }
}

describe('EventReelStudio Frontend Workflow', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  it('loads project, switches 4 audio modes, edits storyboard, renders & downloads MP4/SRT', async () => {
    const sampleProj = buildSampleProject()
    const mockedGet = vi.mocked(apiModule.apiClient.get)
    const mockedPatch = vi.mocked(apiModule.apiClient.patch)
    const mockedPost = vi.mocked(apiModule.apiClient.post)

    mockedGet.mockImplementation((url: string) => {
      if (url === '/event-projects/capabilities') {
        return Promise.resolve({
          data: {
            ffmpeg_available: true,
            gemini_configured: true,
            gemini_model: 'gemini-3.1-flash-lite',
            groq_whisper_configured: true,
            edge_tts_available: true,
            max_project_videos: 12,
            max_video_file_mb: 250,
            max_audio_upload_mb: 50,
            max_logo_upload_mb: 10,
            max_keyframes_per_video: 12,
            aspect_ratios: ['9:16', '16:9', '1:1'],
            styles: ['professional', 'cinematic', 'energetic', 'documentary', 'social_highlight'],
            audio_modes: ['narration_only', 'music_only', 'narration_and_music', 'silent'],
            bundled_music_tracks: [
              { key: 'uplifting_tech', title: 'Uplifting Tech Showcase', mood: 'Bright' },
            ],
          },
        })
      }
      if (url === '/event-projects') {
        return Promise.resolve({ data: [sampleProj] })
      }
      if (url === '/audio/voices') {
        return Promise.resolve({
          data: [
            {
              short_name: 'en-US-AriaNeural',
              friendly_name: 'Aria',
              locale: 'en-US',
              language: 'English (US)',
              gender: 'Female',
              personalities: [],
            },
          ],
        })
      }
      return Promise.resolve({ data: sampleProj })
    })

    mockedPatch.mockResolvedValue({ data: sampleProj })
    mockedPost.mockResolvedValue({ data: sampleProj })

    render(
      <ToastProvider>
        <MemoryRouter>
          <EventReelStudio />
        </MemoryRouter>
      </ToastProvider>
    )

    // Brief & uploaded footage render cleanly
    const nameInput = await screen.findByLabelText(/Event Name/i)
    await waitFor(() => expect(nameInput).toHaveValue('Microsoft Hackathon 2026'))
    expect(screen.getAllByText(/coding_demo\.mp4/i).length).toBeGreaterThanOrEqual(1)
    expect(screen.getByText(/Silent clip/i)).toBeInTheDocument()
    expect(screen.getByText(/Multimodal AI Scene Analysis/i)).toBeInTheDocument()

    // Test all 4 audio modes toggle TTS voice visibility cleanly
    const audioSelect = screen.getByLabelText(/Audio Mode/i) as HTMLSelectElement
    expect(screen.getByLabelText(/Edge TTS Narration Voice/i)).toBeInTheDocument()

    fireEvent.change(audioSelect, { target: { value: 'silent' } })
    expect(screen.queryByLabelText(/Edge TTS Narration Voice/i)).not.toBeInTheDocument()

    fireEvent.change(audioSelect, { target: { value: 'music_only' } })
    expect(screen.queryByLabelText(/Edge TTS Narration Voice/i)).not.toBeInTheDocument()

    fireEvent.change(audioSelect, { target: { value: 'narration_only' } })
    expect(screen.getByLabelText(/Edge TTS Narration Voice/i)).toBeInTheDocument()

    // Save storyboard edits
    fireEvent.click(screen.getByRole('button', { name: /Save Storyboard Edits/i }))
    await waitFor(() => {
      expect(mockedPatch).toHaveBeenCalledWith(
        '/event-projects/10/storyboard',
        expect.objectContaining({ timeline_clips: expect.any(Array) })
      )
    })

    // Final video preview + MP4 & SRT download buttons work
    const dlMp4 = screen.getByRole('button', { name: /Download Final MP4/i })
    const dlSrt = screen.getByRole('button', { name: /Download SRT/i })
    fireEvent.click(dlMp4)
    fireEvent.click(dlSrt)

    await waitFor(() => {
      expect(vi.mocked(apiModule.downloadAuthorizedFile)).toHaveBeenCalledWith(
        '/event-projects/10/file?download=true',
        expect.stringMatching(/\.mp4$/)
      )
      expect(vi.mocked(apiModule.downloadAuthorizedFile)).toHaveBeenCalledWith(
        '/event-projects/10/subtitles.srt',
        expect.stringMatching(/\.srt$/)
      )
    })
  })

  it('switches cleanly to Event Reel Agent tab inside VideoPage without breaking existing tabs', async () => {
    const mockedGet = vi.mocked(apiModule.apiClient.get)
    mockedGet.mockImplementation((url: string) => {
      if (url === '/event-projects' || url === '/audio/voices' || url === '/video') {
        return Promise.resolve({ data: [] })
      }
      return Promise.resolve({
        data: {
          ffmpeg_available: true,
          gemini_configured: true,
          groq_whisper_configured: true,
          edge_tts_available: true,
          coverr_configured: true,
          max_project_videos: 12,
          max_video_file_mb: 250,
          max_audio_upload_mb: 50,
          max_logo_upload_mb: 10,
          bundled_music_tracks: [],
          aspect_ratios: ['9:16', '16:9', '1:1'],
          transitions: ['crossfade', 'none'],
        },
      })
    })

    render(
      <ToastProvider>
        <MemoryRouter initialEntries={['/video?tab=event']}>
          <VideoPage />
        </MemoryRouter>
      </ToastProvider>
    )

    expect(await screen.findByText(/1\. Event Information & Project Setup/i)).toBeInTheDocument()
    expect(screen.getByRole('button', { name: /AI Video Producer/i })).toBeInTheDocument()
    expect(screen.getByRole('button', { name: /Event Reel Agent/i })).toBeInTheDocument()
    expect(screen.getByRole('button', { name: /Repurpose Video/i })).toBeInTheDocument()
  })
})

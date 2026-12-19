import '@testing-library/jest-dom/vitest'
import { describe, it, expect, vi, beforeEach } from 'vitest'
import { fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { ToastProvider } from '../contexts/ToastContext'
import { AudioNarrationPanel } from '../components/AudioNarrationPanel'
import { VideoProducerStudio } from '../components/VideoProducerStudio'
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
  fetchAuthorizedBlobUrl: vi.fn().mockResolvedValue('blob:mock-media-url'),
  downloadAuthorizedFile: vi.fn().mockResolvedValue(undefined),
}))

const mockedApi = apiModule.apiClient as unknown as {
  get: ReturnType<typeof vi.fn>
  post: ReturnType<typeof vi.fn>
  patch: ReturnType<typeof vi.fn>
}

describe('Audio Narration & Video Producer UI', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  it('renders AudioNarrationPanel, selects voice, generates and downloads MP3', async () => {
    mockedApi.get.mockResolvedValueOnce({
      data: [
        {
          short_name: 'en-US-AriaNeural',
          friendly_name: 'Microsoft Aria Online (Natural) - English (United States)',
          locale: 'en-US',
          language: 'English (United States)',
          gender: 'Female',
          personalities: ['Positive'],
        },
        {
          short_name: 'te-IN-ShrutiNeural',
          friendly_name: 'Microsoft Shruti Online (Natural) - Telugu (India)',
          locale: 'te-IN',
          language: 'Telugu (India)',
          gender: 'Female',
          personalities: ['Friendly'],
        },
      ],
    })

    mockedApi.post.mockResolvedValueOnce({
      data: {
        id: 11,
        content_item_id: null,
        title: 'Test Voiceover',
        source_text: 'Hello creator world!',
        voice: 'en-US-AriaNeural',
        language: 'English (United States)',
        rate: '+0%',
        pitch: '+0Hz',
        mime_type: 'audio/mpeg',
        size_bytes: 12400,
        duration_seconds: 2.5,
        status: 'ready',
        error_message: '',
        audio_ready: true,
        created_at: new Date().toISOString(),
        updated_at: new Date().toISOString(),
      },
    })

    render(
      <ToastProvider>
        <AudioNarrationPanel initialTitle="Test Voiceover" initialText="Hello creator world!" />
      </ToastProvider>
    )

    await waitFor(() => {
      expect(screen.getByLabelText(/Neural Voice/i)).toBeInTheDocument()
    })

    fireEvent.click(screen.getByRole('button', { name: /Generate Audio \(MP3\)/i }))

    await waitFor(() => {
      expect(mockedApi.post).toHaveBeenCalledWith(
        '/audio/generate',
        expect.objectContaining({
          text: 'Hello creator world!',
          voice: 'en-US-AriaNeural',
        })
      )
    })

    await waitFor(() => {
      expect(screen.getByRole('button', { name: /Download MP3/i })).toBeInTheDocument()
      expect(screen.getByText(/MP3 Ready/i)).toBeInTheDocument()
    })
  })

  it('renders VideoProducerStudio with stock video search, selection, and assembly controls', async () => {
    mockedApi.get.mockImplementation((url: string) => {
      if (url === '/video-studio/capabilities') {
        return Promise.resolve({
          data: {
            ffmpeg_available: true,
            edge_tts_available: true,
            stock_video_provider: 'coverr',
            coverr_configured: true,
            attribution_credit: 'Videos by Coverr',
            attribution_url: 'https://coverr.co/?utm_source=creatoros_ai&utm_medium=referral&utm_campaign=api',
            max_stock_clip_mb: 80,
            aspect_ratios: ['9:16', '16:9', '1:1'],
            transitions: ['crossfade', 'none'],
          },
        })
      }
      if (url === '/content') {
        return Promise.resolve({ data: [] })
      }
      if (url === '/audio') {
        return Promise.resolve({ data: [] })
      }
      if (url === '/video-studio/projects') {
        return Promise.resolve({ data: [] })
      }
      if (url === '/audio/voices') {
        return Promise.resolve({
          data: [
            {
              short_name: 'en-US-AriaNeural',
              friendly_name: 'Microsoft Aria',
              locale: 'en-US',
              language: 'English (United States)',
              gender: 'Female',
              personalities: [],
            },
          ],
        })
      }
      if (url === '/stock-videos/search') {
        return Promise.resolve({
          data: {
            provider: 'coverr',
            query: 'coding',
            page: 1,
            per_page: 9,
            total_results: 1,
            attribution_credit: 'Videos by Coverr',
            attribution_url: 'https://coverr.co/?utm_source=creatoros_ai&utm_medium=referral&utm_campaign=api',
            results: [
              {
                provider: 'coverr',
                external_id: 'ewaZWXUxd7',
                title: 'Coding sequences',
                thumbnail_url: 'https://cdn.coverr.co/videos/coverr-coding-sequences-9906/thumbnail?width=640',
                preview_url: 'https://cdn.coverr.co/videos/coverr-coding-sequences-9906/360p.mp4',
                download_url: 'https://cdn.coverr.co/videos/coverr-coding-sequences-9906/1080p.mp4',
                duration: 14.96,
                width: 1920,
                height: 1080,
                aspect_ratio: '16:9',
                available_resolutions: ['360p preview', '1080p HD'],
                author_name: 'Coverr',
                author_url: 'https://coverr.co/?utm_source=creatoros_ai&utm_medium=referral&utm_campaign=api',
                source_url: 'https://coverr.co/videos/coding-sequences-ewazwxuxd7',
                attribution_text: 'Videos by Coverr',
                scene_label: '',
              },
            ],
          },
        })
      }
      return Promise.resolve({ data: [] })
    })

    render(
      <ToastProvider>
        <MemoryRouter>
          <VideoProducerStudio />
        </MemoryRouter>
      </ToastProvider>
    )

    await waitFor(() => {
      expect(screen.getByText(/Stock Footage Search \(Coverr\)/i)).toBeInTheDocument()
    })

    const searchInput = screen.getByLabelText(/Stock video search query/i)
    fireEvent.change(searchInput, { target: { value: 'coding' } })
    fireEvent.click(screen.getByRole('button', { name: /Search Footage/i }))

    await waitFor(() => {
      expect(screen.getByText('Coding sequences')).toBeInTheDocument()
      expect(screen.getByText('1080p HD')).toBeInTheDocument()
    })

    fireEvent.click(screen.getByRole('button', { name: /Select Clip/i }))

    await waitFor(() => {
      expect(screen.getByText(/Selected Clips & Final Video Assembly \(1\)/i)).toBeInTheDocument()
    })
  })

  it('renders collapsible Video Credits below final video without raw URLs', async () => {
    const coverrUrl1 =
      'https://coverr.co/videos/coding-sequences-ewazwxuxd7?utm_source=creatoros_ai&utm_medium=referral&utm_campaign=api'
    const coverrUrl2 =
      'https://coverr.co/videos/vertical-shot-of-a-balloon-jpcouuhrla?utm_source=creatoros_ai&utm_medium=referral&utm_campaign=api'

    mockedApi.get.mockImplementation((url: string) => {
      if (url === '/video-studio/capabilities') {
        return Promise.resolve({
          data: {
            ffmpeg_available: true,
            edge_tts_available: true,
            stock_video_provider: 'coverr',
            coverr_configured: true,
            attribution_credit: 'Videos by Coverr',
            attribution_url:
              'https://coverr.co/?utm_source=creatoros_ai&utm_medium=referral&utm_campaign=api',
            max_stock_clip_mb: 80,
            aspect_ratios: ['9:16', '16:9', '1:1'],
            transitions: ['crossfade', 'none'],
          },
        })
      }
      if (url === '/video-studio/projects') {
        return Promise.resolve({
          data: [
            {
              id: 5,
              content_item_id: null,
              audio_id: null,
              title: 'Completed Coverr Project',
              script_text: 'Test script',
              aspect_ratio: '9:16',
              transition_style: 'crossfade',
              selected_clips: [
                {
                  provider: 'coverr',
                  external_id: 'ewaZWXUxd7',
                  title: 'Coding sequences',
                  thumbnail_url: 'https://cdn.coverr.co/videos/coverr-coding/thumb.jpg',
                  preview_url: 'https://cdn.coverr.co/videos/coverr-coding/360p.mp4',
                  download_url: 'https://cdn.coverr.co/videos/coverr-coding/1080p.mp4',
                  duration: 14.96,
                  width: 1920,
                  height: 1080,
                  aspect_ratio: '16:9',
                  available_resolutions: ['360p preview', '1080p HD'],
                  author_name: 'Coverr',
                  author_url:
                    'https://coverr.co/?utm_source=creatoros_ai&utm_medium=referral&utm_campaign=api',
                  source_url: coverrUrl1,
                  attribution_text: 'Videos by Coverr',
                  scene_label: '',
                },
                {
                  provider: 'coverr',
                  external_id: 'JpCOUuHrLa',
                  title: 'Vertical shot of a balloon',
                  thumbnail_url: 'https://cdn.coverr.co/videos/coverr-balloon/thumb.jpg',
                  preview_url: 'https://cdn.coverr.co/videos/coverr-balloon/360p.mp4',
                  download_url: 'https://cdn.coverr.co/videos/coverr-balloon/1080p.mp4',
                  duration: 10.1,
                  width: 1080,
                  height: 1920,
                  aspect_ratio: '9:16',
                  available_resolutions: ['360p preview', '1080p HD'],
                  author_name: 'Coverr',
                  author_url:
                    'https://coverr.co/?utm_source=creatoros_ai&utm_medium=referral&utm_campaign=api',
                  source_url: coverrUrl2,
                  attribution_text: 'Videos by Coverr',
                  scene_label: '',
                },
              ],
              status: 'completed',
              progress_percent: 100,
              progress_message: 'Ready',
              output_ready: true,
              output_duration_seconds: 12.0,
              output_size_bytes: 1048576,
              attribution_summary: `Videos by Coverr (${coverrUrl1}) | Videos by Coverr (${coverrUrl2})`,
              error_message: '',
              audio: null,
              created_at: new Date().toISOString(),
              updated_at: new Date().toISOString(),
            },
          ],
        })
      }
      return Promise.resolve({ data: [] })
    })

    render(
      <ToastProvider>
        <MemoryRouter>
          <VideoProducerStudio />
        </MemoryRouter>
      </ToastProvider>
    )

    // Collapsed by default: Video Credits heading + Videos by Coverr link are visible, raw URLs are NOT rendered as text
    const toggleBtn = await screen.findByRole('button', { name: /Video Credits/i })
    expect(toggleBtn).toHaveAttribute('aria-expanded', 'false')
    const creditsCard = toggleBtn.closest('div')?.parentElement as HTMLElement
    expect(creditsCard).toBeTruthy()
    expect(
      within(creditsCard).getByRole('link', { name: /Videos by Coverr/i })
    ).toHaveAttribute(
      'href',
      'https://coverr.co/?utm_source=creatoros_ai&utm_medium=referral&utm_campaign=api'
    )
    expect(screen.queryByText(/coding-sequences-ewazwxuxd7/i)).not.toBeInTheDocument()
    expect(screen.queryByRole('link', { name: 'Coverr Video 1' })).not.toBeInTheDocument()

    // Expand Video Credits -> clean clickable labels with preserved destination hrefs
    fireEvent.click(toggleBtn)
    expect(toggleBtn).toHaveAttribute('aria-expanded', 'true')
    const link1 = within(creditsCard).getByRole('link', { name: 'Coverr Video 1' })
    const link2 = within(creditsCard).getByRole('link', { name: 'Coverr Video 2' })
    expect(link1).toHaveAttribute('href', coverrUrl1)
    expect(link2).toHaveAttribute('href', coverrUrl2)
    expect(screen.queryByText(/https:\/\/coverr\.co\/videos\//i)).not.toBeInTheDocument()
  })
})

import '@testing-library/jest-dom/vitest'
import { describe, it, expect, vi, beforeEach } from 'vitest'
import { fireEvent, render, screen, waitFor } from '@testing-library/react'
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
            stock_video_provider: 'pixabay',
            pixabay_configured: true,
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
            provider: 'pixabay',
            query: 'coding',
            page: 1,
            per_page: 9,
            total_results: 1,
            results: [
              {
                provider: 'pixabay',
                external_id: '777',
                title: 'Developer typing code',
                thumbnail_url: 'https://cdn.pixabay.com/video/777/thumb.jpg',
                preview_url: 'https://cdn.pixabay.com/video/777/777_small.mp4',
                download_url: 'https://cdn.pixabay.com/video/777/777_medium.mp4',
                duration: 10,
                width: 1280,
                height: 720,
                aspect_ratio: '16:9',
                author_name: 'Sam Filmmaker',
                author_url: 'https://pixabay.com/users/sam-77/',
                source_url: 'https://pixabay.com/videos/id-777/',
                attribution_text: 'Video by Sam Filmmaker on Pixabay',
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
      expect(screen.getByText(/Stock Footage Search \(Pixabay\)/i)).toBeInTheDocument()
    })

    const searchInput = screen.getByLabelText(/Stock video search query/i)
    fireEvent.change(searchInput, { target: { value: 'coding' } })
    fireEvent.click(screen.getByRole('button', { name: /Search Footage/i }))

    await waitFor(() => {
      expect(screen.getByText('Developer typing code')).toBeInTheDocument()
      expect(screen.getByText('Sam Filmmaker')).toBeInTheDocument()
    })

    fireEvent.click(screen.getByRole('button', { name: /Select Clip/i }))

    await waitFor(() => {
      expect(screen.getByText(/Selected Clips & Final Video Assembly \(1\)/i)).toBeInTheDocument()
    })
  })
})

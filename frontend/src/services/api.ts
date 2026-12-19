import axios from 'axios'

const BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api/v1'

export const TOKEN_STORAGE_KEY = 'creatoros_access_token'

export const apiClient = axios.create({
  baseURL: BASE_URL,
  timeout: 45000,
  headers: {
    'Content-Type': 'application/json',
  },
})

apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem(TOKEN_STORAGE_KEY)
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

export function extractApiError(err: unknown, fallback = 'Request failed'): string {
  if (axios.isAxiosError(err)) {
    const detail = err.response?.data?.detail
    if (typeof detail === 'string') return detail
    if (Array.isArray(detail) && detail.length > 0) {
      return detail.map((d) => d.msg || JSON.stringify(d)).join('; ')
    }
    if (typeof detail === 'object' && detail !== null && 'message' in detail) {
      return String((detail as { message: unknown }).message)
    }
    if (err.message) return err.message
  }
  if (err instanceof Error) return err.message
  return fallback
}

export async function fetchAuthorizedBlobUrl(apiPath: string): Promise<string> {
  const token = localStorage.getItem(TOKEN_STORAGE_KEY)
  const normalizedPath = apiPath.startsWith('/') ? apiPath : `/${apiPath}`
  const resp = await fetch(`${BASE_URL}${normalizedPath}`, {
    headers: token ? { Authorization: `Bearer ${token}` } : {},
  })
  if (!resp.ok) {
    let message = `Request failed (${resp.status})`
    try {
      const data = (await resp.json()) as { detail?: unknown }
      if (typeof data?.detail === 'string') message = data.detail
    } catch {
      // ignore non-JSON body
    }
    throw new Error(message)
  }
  const blob = await resp.blob()
  return URL.createObjectURL(blob)
}

export async function downloadAuthorizedFile(apiPath: string, filename: string): Promise<void> {
  const objectUrl = await fetchAuthorizedBlobUrl(apiPath)
  try {
    const a = document.createElement('a')
    a.href = objectUrl
    a.download = filename
    document.body.appendChild(a)
    a.click()
    a.remove()
  } finally {
    URL.revokeObjectURL(objectUrl)
  }
}

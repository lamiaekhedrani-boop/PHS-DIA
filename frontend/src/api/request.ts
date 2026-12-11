import { accessToken, clearSession, session } from '../auth/session'

export class ApiError extends Error {
  constructor(message: string, readonly status: number) {
    super(message)
  }
}

export async function request<T>(path: string, method = 'GET', data?: unknown, format: 'json' | 'blob' = 'json'): Promise<T> {
  const token = await accessToken()
  const response = await fetch(`/api${path}`, {
    method,
    headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' },
    body: data === undefined ? null : JSON.stringify(data),
    cache: 'no-store',
  })
  if (response.status === 401 && session.token === token) await clearSession()
  if (!response.ok) {
    const error = await response.json().catch(() => undefined)
    throw new ApiError(typeof error?.detail === 'string' ? error.detail : 'Le service est indisponible.', response.status)
  }
  if (response.status === 204) return undefined as T
  if (format === 'blob') return await response.blob() as T
  return response.json() as Promise<T>
}

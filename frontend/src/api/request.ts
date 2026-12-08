import { session } from '../auth/session'

export async function request<T>(path: string, method = 'GET', data?: unknown, format: 'json' | 'blob' = 'json'): Promise<T> {
  if (!session.token || session.isTokenExpired()) {
    await session.clearToken()
    throw new Error('Votre session a expiré.')
  }
  const response = await fetch(`/api${path}`, {
    method,
    headers: { Authorization: `Bearer ${session.token}`, 'Content-Type': 'application/json' },
    body: data === undefined ? null : JSON.stringify(data),
    cache: 'no-store',
  })
  if (response.status === 401) await session.clearToken()
  if (!response.ok) {
    const error = await response.json().catch(() => undefined)
    throw new Error(typeof error?.detail === 'string' ? error.detail : 'Le service est indisponible.')
  }
  if (response.status === 204) return undefined as T
  if (format === 'blob') return await response.blob() as T
  return response.json() as Promise<T>
}

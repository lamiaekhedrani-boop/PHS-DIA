import { session } from '../auth/session'
import type { Account, AccountInput } from '../types/security'

async function request<T>(path: string, method = 'GET', data?: unknown): Promise<T> {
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
  return response.json() as Promise<T>
}

export const fetchIdentity = () => request<Account>('/auth/me')
export const fetchAccounts = () => request<Account[]>('/users')

export async function saveAccount(data: AccountInput, id?: string) {
  if (id) {
    await request<Account>(`/users/${encodeURIComponent(id)}`, 'PUT', data)
    return
  }
  const result = await request<{ account: Account; temporaryPassword: string }>('/users', 'POST', data)
  return result.temporaryPassword
}

export async function setAccountStatus(id: string, status: Account['status']) {
  await request<Account>(`/users/${encodeURIComponent(id)}/status`, 'PUT', { active: status === 'Actif' })
}

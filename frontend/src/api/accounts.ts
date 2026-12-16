import { request } from './request'
import type { Account, AccountInput } from '../types/security'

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

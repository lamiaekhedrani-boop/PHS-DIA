import type { Account, Alert, Dataset, Event, Model } from '../types/security'
import { saveAccount, setAccountStatus } from './accounts'
import { request } from './request'
import type { SecurityService } from './security'

type AuditEvent = Omit<Event, 'target'> & { target: string | null; result: string }
type StoredAlert = Alert & { date: string; subject: string | null; kind: string; actor?: string }

export async function loadSecurity(accounts: readonly Account[]): Promise<{
  service: SecurityService
  authenticationAvailable: boolean
  authenticationLastSuccess: string | null
}> {
  const [events, audit, alerts, datasets, models, collection] = await Promise.all([
    request<Event[]>('/audit/authentication?limit=1000'),
    request<AuditEvent[]>('/audit/business?limit=1000'),
    request<StoredAlert[]>('/alerts?limit=1000'),
    request<Dataset[]>('/ml/datasets'),
    request<Model[]>('/ml/models'),
    request<{ available: boolean; lastSuccessAt: string | null }>('/audit/collection-status'),
  ])
  return {
    authenticationAvailable: collection.available,
    authenticationLastSuccess: collection.lastSuccessAt,
    service: {
      accounts: () => accounts,
      events: () => events,
      audit: () => audit.map(item => ({ ...item, target: item.target ?? '—', action: item.action })),
      alerts: () => alerts,
      datasets: () => datasets,
      models: () => models,
      saveAccount,
      setAccountStatus,
      acknowledge: id => request<void>(`/alerts/${id}/acknowledge`, 'PUT'),
      async importDataset(file) {
        if (file.size > 2_000_000) throw new Error('Choisissez un CSV synthétique de 2 Mo maximum.')
        await request('/ml/datasets', 'POST', { name: file.name, content: await file.text() })
      },
      downloadSynthetic: () => request<Blob>('/ml/datasets/synthetic.csv', 'GET', undefined, 'blob'),
      async train(id) { await request(`/ml/datasets/${id}/train`, 'POST') },
      decide: (version, approve) => request<void>(`/ml/models/${version}/decision`, 'PUT', { approve }),
    },
  }
}

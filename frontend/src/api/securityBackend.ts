import type { Dataset, Model } from '../types/security'
import { request } from './request'
import type { SecurityService } from './security'

export type ModelService = Pick<SecurityService,
  'datasets' | 'models' | 'downloadSynthetic' | 'importDataset' | 'train' | 'decide'>

export async function loadSecurity(): Promise<ModelService> {
  const [datasets, models] = await Promise.all([
    request<Dataset[]>('/ml/datasets'),
    request<Model[]>('/ml/models'),
  ])
  return {
    datasets: () => datasets,
    models: () => models,
    async importDataset(file) {
      if (file.size > 2_000_000) throw new Error('Choisissez un CSV synthétique de 2 Mo maximum.')
      await request('/ml/datasets', 'POST', { name: file.name, content: await file.text() })
    },
    downloadSynthetic: () => request<Blob>('/ml/datasets/synthetic.csv', 'GET', undefined, 'blob'),
    async train(id) { await request(`/ml/datasets/${id}/train`, 'POST') },
    decide: (version, approve) => request<void>(`/ml/models/${version}/decision`, 'PUT', { approve }),
  }
}

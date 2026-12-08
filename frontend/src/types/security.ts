export type Role = 'ADMIN_SYS' | 'ADMIN_HOSP' | 'ASSISTANT' | 'MEDECIN'
export type Actor = { role: Role; id: string }
export type AccountInput = { username: string; email: string; firstName: string; lastName: string; role: Role }
export type Account = AccountInput & { id: string; status: 'Actif' | 'Désactivé' | 'Verrouillé' | 'Synchronisation requise' }
export type Event = { id: string; date: string; actor: string; action: string; target: string; ip?: string | null; result?: string }
export type Alert = { id: string; eventId: string; severity: 'Haute' | 'Moyenne' | 'Faible'; rule: string; handledAt?: string; date?: string; actor?: string | null; kind?: string; score?: number | null }
export type Dataset = { id: string; name: string; size: number; date: string; actor: string; rows: number }
export type Model = { version: number; datasetId: string; date: string; train: number; test: number; status: 'Entraîné' | 'Actif' | 'Rejeté' | 'Archivé'; evaluation?: ModelEvaluation | null }

export type ModelMetrics = {
  accuracy: number | null; precision: number | null; recall: number | null; f1: number | null
  tn: number; fp: number; fn: number; tp: number; normal: number; anomaly: number
}
export type ModelEvaluation = {
  recipe: string; featureVersion: string; datasetSha256: string; sklearn: string
  parameters: Record<string, number | string>; threshold: number
  activeVersion: number | null; comparisonState: 'compared' | 'no_active' | 'incompatible'
  train: ModelMetrics; test: ModelMetrics
  benchmark: {
    version: string; sha256: string
    candidate: ModelMetrics; active: ModelMetrics | null
    delta: Partial<Record<'accuracy' | 'precision' | 'recall' | 'f1', number>>
  }
}

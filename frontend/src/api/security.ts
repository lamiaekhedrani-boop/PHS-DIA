import type { Account, AccountInput, Alert, Dataset, Event, Model } from '../types/security'

export interface SecurityService {
  accounts(): readonly Account[]
  events(): readonly Event[]
  audit(): readonly Event[]
  alerts(): readonly Alert[]
  datasets(): readonly Dataset[]
  models(): readonly Model[]
  saveAccount(input: AccountInput, id?: string): void
  setAccountStatus(id: string, status: Account['status']): void
  acknowledge(id: string): void
  importDataset(file: File): Promise<void>
  train(datasetId: string): void
  decide(version: number, approve: boolean): void
}

import type { Account, AccountInput, Alert, Dataset, Event, Model } from '../types/security'

export interface SecurityService {
  accounts(): readonly Account[]
  events(): readonly Event[]
  audit(): readonly Event[]
  alerts(): readonly Alert[]
  datasets(): readonly Dataset[]
  models(): readonly Model[]
  saveAccount(input: AccountInput, id?: string): void | string | Promise<void | string>
  setAccountStatus(id: string, status: Account['status']): void
  acknowledge(id: string): void | Promise<void>
  importDataset(file: File): Promise<void>
  downloadSynthetic?(): Promise<Blob>
  train(datasetId: string): void | Promise<void>
  decide(version: number, approve: boolean): void | Promise<void>
}

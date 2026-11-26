import type { ClinicalPatient, EntryKind, MedicalRecord } from '../types/records'

export interface RecordService {
  patients(): readonly ClinicalPatient[]
  read(patientId: string): Promise<MedicalRecord>
  save(patientId: string, kind: EntryKind, content: string, entryId?: string): void
}

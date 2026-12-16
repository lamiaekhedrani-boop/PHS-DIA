import type { ClinicalPatient, EntryKind, MedicalEntry, MedicalRecord } from '../types/records'

export interface RecordService {
  patients(): readonly ClinicalPatient[]
  authoredActivity(): readonly (Pick<MedicalEntry, 'id' | 'kind' | 'createdAt'> & { patientId: string })[]
  read(patientId: string): Promise<MedicalRecord>
  save(patientId: string, kind: EntryKind, content: string, entryId?: string): void | Promise<void>
}

export type ClinicalPatient = { id: string; firstName: string; lastName: string; assignedAt: string }
export type EntryKind = 'Diagnostic' | 'Prescription' | 'Observation'
export type MedicalEntry = { id: string; kind: EntryKind; content: string; authorId: string; author: string; createdAt: string; updatedAt?: string }
export type MedicalRecord = { patient: ClinicalPatient; entries: MedicalEntry[]; doctors: string[]; services: string[] }

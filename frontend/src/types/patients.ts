export type PatientInput = { firstName: string; lastName: string; birthDate: string; sex: string; information: string }
export type Patient = PatientInput & { id: string; createdBy: string; createdAt: string }
export type AssignmentKind = 'doctor' | 'service'
export type Assignment = { id: string; kind: AssignmentKind; targetId: string; label: string; start: string; end?: string }
export type AssignmentTarget = { id: string; label: string }

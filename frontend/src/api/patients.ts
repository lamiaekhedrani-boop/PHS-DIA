import type { Assignment, AssignmentKind, AssignmentTarget, Patient, PatientInput } from '../types/patients'

export interface PatientService {
  search?(search: string, status: string, offset: number, limit: number): Promise<{items: { patient: Patient; assignments: Assignment[] }[]; total: number}>
  read?(id: string): Promise<Patient>
  list(): readonly Patient[]
  save(input: PatientInput, id?: string): string | Promise<string>
  assignments(patientId: string): readonly Assignment[]
  targets(kind: AssignmentKind): readonly AssignmentTarget[]
  assign(patientId: string, kind: AssignmentKind, targetId: string, previousId?: string): void | Promise<void>
  removeAssignment(patientId: string, assignmentId: string): void | Promise<void>
}

import type { Assignment, AssignmentKind, AssignmentTarget, Patient, PatientInput } from '../types/patients'

export interface PatientService {
  list(): readonly Patient[]
  save(input: PatientInput, id?: string): string | Promise<string>
  assignments(patientId: string): readonly Assignment[]
  targets(kind: AssignmentKind): readonly AssignmentTarget[]
  assign(patientId: string, kind: AssignmentKind, targetId: string, previousId?: string): void | Promise<void>
  removeAssignment(patientId: string, assignmentId: string): void | Promise<void>
}

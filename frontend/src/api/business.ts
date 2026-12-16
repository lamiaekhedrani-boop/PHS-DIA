import type { Assignment, AssignmentTarget, Patient } from '../types/patients'
import type { ClinicalPatient, MedicalRecord } from '../types/records'
import type { PatientService } from './patients'
import type { RecordService } from './records'
import { request } from './request'

export async function loadPatients(includeDirectory = true): Promise<PatientService> {
  const [patients, doctors, services] = includeDirectory ? await Promise.all([
    request<Patient[]>('/patients'),
    request<AssignmentTarget[]>('/assignment-targets/doctor'),
    request<AssignmentTarget[]>('/assignment-targets/service'),
  ]) : [[], [], []]
  const assignments = new Map(await Promise.all(patients.map(async patient => [
    patient.id, await request<Assignment[]>(`/patients/${patient.id}/assignments`),
  ] as const)))

  return {
    list: () => patients,
    read: id => request<Patient>(`/patients/${encodeURIComponent(id)}`),
    async search(search, status, offset, limit) {
      const params = new URLSearchParams({ paged: 'true', limit: String(limit), offset: String(offset), search })
      if (status) params.set('assigned', String(status === 'yes'))
      const { items, total } = await request<{items: Patient[]; total: number}>(`/patients?${params}`)
      return {
        total,
        items: await Promise.all(items.map(async patient => ({
          patient,
          assignments: (await request<Assignment[]>(`/patients/${patient.id}/assignments`)).filter(item => !item.end),
        }))),
      }
    },
    assignments: id => assignments.get(id) ?? [],
    targets: kind => kind === 'doctor' ? doctors : services,
    async save(data, id) {
      return (await request<Patient>(id ? `/patients/${id}` : '/patients', id ? 'PUT' : 'POST', data)).id
    },
    async assign(id, kind, targetId, previousId) {
      await request(`/patients/${id}/assignments`, 'POST', { kind, targetId, previousId })
    },
    async removeAssignment(id, assignmentId) {
      await request<void>(`/patients/${id}/assignments/${assignmentId}`, 'DELETE')
    },
  }
}

export async function loadRecords(): Promise<RecordService> {
  const [patients, activity] = await Promise.all([
    request<ClinicalPatient[]>('/records/patients'),
    request<ReturnType<RecordService['authoredActivity']>>('/records/activity'),
  ])
  return {
    patients: () => patients,
    authoredActivity: () => activity,
    read: id => request<MedicalRecord>(`/records/${encodeURIComponent(id)}`),
    async save(id, kind, content, entryId) {
      const path = `/records/${encodeURIComponent(id)}/entries`
      await request(entryId ? `${path}/${encodeURIComponent(entryId)}` : path, entryId ? 'PUT' : 'POST', { kind, content })
    },
  }
}

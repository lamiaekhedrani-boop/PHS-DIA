import type { RecordService } from '../api/records'
import type { Account, Actor } from '../types/security'
import type { MedicalEntry } from '../types/records'
import type { createPatientStore } from './patients'

export function createRecordStore(patientStore: ReturnType<typeof createPatientStore>, accounts: () => readonly Account[], log: (actor: Actor, action: string, target: string) => void) {
  const historicalDate = new Date(Date.now() - 86_400_000).toISOString()
  const records = new Map<string, MedicalEntry[]>([
    ['PAT-2', [
      { id: 'ENT-2', kind: 'Observation', content: 'Observation fictive de suivi.', authorId: 'demo-4-1', author: 'Profil Démo 4.1', createdAt: historicalDate },
      { id: 'ENT-1', kind: 'Diagnostic', content: 'Conclusion fictive du bilan initial.', authorId: 'demo-4-2', author: 'Profil Démo 4.2', createdAt: historicalDate },
    ]],
    ['PAT-3', [{ id: 'ENT-3', kind: 'Prescription', content: 'Prescription fictive de démonstration.', authorId: 'demo-4-1', author: 'Profil Démo 4.1', createdAt: historicalDate }]],
  ])
  return function forActor(actor: Actor): RecordService {
    const access = patientStore.clinicalAccess(actor)
    return {
      patients: access.list,
      authoredActivity() {
        return access.list().flatMap(patient => (records.get(patient.id) ?? [])
          .filter(item => item.authorId === actor.id)
          .map(({ id, kind, createdAt }) => ({ id, kind, createdAt, patientId: patient.id })))
          .sort((a, b) => b.createdAt.localeCompare(a.createdAt))
      },
      async read(id) {
        const { patient, assignments } = access.require(id)
        const entries = (records.get(id) ?? []).map(item => ({ ...item }))
        log(actor, 'Consultation de dossier médical', id)
        return {
          patient, entries,
          doctors: [...new Set([...assignments.filter(item => item.kind === 'doctor').map(item => item.label), ...entries.map(item => item.author)])],
          services: [...new Set(assignments.filter(item => item.kind === 'service').map(item => item.label))],
        }
      },
      save(id, kind, content, entryId) {
        access.require(id)
        const trimmed = content.trim()
        if (!trimmed || trimmed.length > 2000) throw new Error('Saisissez un contenu de 1 à 2 000 caractères.')
        const entries = records.get(id) ?? []
        const now = new Date().toISOString()
        if (entryId) {
          const entry = entries.find(item => item.id === entryId && item.authorId === actor.id)
          if (!entry || entry.kind !== kind) throw new Error('Seul l’auteur autorisé peut modifier cette entrée.')
          Object.assign(entry, { content: trimmed, updatedAt: now })
        } else {
          const author = accounts().find(item => item.id === actor.id)
          entries.unshift({ id: crypto.randomUUID(), kind, content: trimmed, authorId: actor.id, author: author ? `${author.firstName} ${author.lastName}` : actor.id, createdAt: now })
          records.set(id, entries)
        }
        log(actor, entryId ? 'Modification d’entrée médicale' : 'Ajout d’entrée médicale', id)
      },
    }
  }
}

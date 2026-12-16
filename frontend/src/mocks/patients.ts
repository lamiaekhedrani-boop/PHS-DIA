import type { PatientService } from '../api/patients'
import type { Assignment, AssignmentKind, AssignmentTarget, Patient } from '../types/patients'
import type { Account, Actor } from '../types/security'

const services: AssignmentTarget[] = [
  { id: 's1', label: 'Médecine générale' }, { id: 's2', label: 'Cardiologie' }, { id: 's3', label: 'Pédiatrie' },
]

export function createPatientStore(listAccounts: () => readonly Account[], log: (actor: Actor, action: string, target: string) => void) {
  const patients: Patient[] = Array.from({ length: 19 }, (_, index) => ({
    id: `PAT-${index + 1}`, firstName: 'Patient', lastName: `Synthétique ${String(index + 1).padStart(2, '0')}`,
    birthDate: `19${72 + index}-04-12`, sex: index % 2 ? 'Féminin' : 'Masculin', information: 'Dossier administratif fictif.',
    createdBy: ['demo-2-1', 'demo-3-1', 'demo-3-2'][index % 3] ?? 'demo-2-1',
    createdAt: new Date(Date.now() - (index + 1) * 86_400_000).toISOString(),
  }))
  const assignments = new Map<string, Assignment[]>(patients.slice(0, 16).map((patient, index) => {
    const targetId = index % 3 === 0 ? 'demo-4-2' : 'demo-4-1'
    const service = services[index % services.length] ?? services[0]
    return [patient.id, [
      { id: `M-${patient.id}`, kind: 'doctor', targetId, label: index % 3 === 0 ? 'Profil Démo 4.2' : 'Profil Démo 4.1', start: patient.createdAt },
      ...(service ? [{ id: `S-${patient.id}`, kind: 'service' as const, targetId: service.id, label: service.label, start: patient.createdAt }] : []),
    ]]
  }))
  const targets = (kind: AssignmentKind) => kind === 'service' ? services.map(item => ({ ...item })) : listAccounts()
    .filter(item => item.role === 'MEDECIN' && item.status === 'Actif')
    .map(item => ({ id: item.id, label: `${item.firstName} ${item.lastName}` }))

  function forActor(actor: Actor): PatientService {
    const isAdministrative = actor.role === 'ADMIN_HOSP' || actor.role === 'ASSISTANT'
    const visible = (patient: Patient) => actor.role === 'ADMIN_HOSP' || (actor.role === 'ASSISTANT' && patient.createdBy === actor.id)
    function requirePatient(id: string) {
      const patient = patients.find(item => item.id === id && visible(item))
      if (!patient) throw new Error('Accès refusé au dossier administratif.')
      return patient
    }

    return {
      list() {
        if (!isAdministrative) throw new Error('Accès refusé aux dossiers administratifs.')
        return patients.filter(visible).map(item => ({ ...item }))
      },
      save(input, id) {
        if (!isAdministrative) throw new Error('Accès refusé aux dossiers administratifs.')
        if (!input.firstName.trim() || !input.lastName.trim() || !input.birthDate || input.birthDate > new Date().toISOString().slice(0, 10) || !input.sex) {
          throw new Error('Vérifiez les champs obligatoires et la date de naissance.')
        }
        const patient = id ? requirePatient(id) : undefined
        const saved = { ...input, id: patient?.id ?? `PAT-${patients.length + 1}`, createdAt: patient?.createdAt ?? new Date().toISOString(), createdBy: patient?.createdBy ?? actor.id }
        if (patient) Object.assign(patient, saved)
        else patients.unshift(saved)
        log(actor, patient ? 'Modification de dossier' : 'Création de dossier', saved.id)
        return saved.id
      },
      assignments(id) {
        requirePatient(id)
        return (assignments.get(id) ?? []).map(item => ({ ...item }))
      },
      targets(kind) {
        if (!isAdministrative) throw new Error('Accès refusé aux affectations.')
        return targets(kind)
      },
      assign(id, kind, targetId, previousId) {
        requirePatient(id)
        const history = assignments.get(id) ?? []
        const previous = previousId ? history.find(item => item.id === previousId && item.kind === kind && !item.end) : undefined
        const target = targets(kind).find(item => item.id === targetId)
        if (!target || (previousId && !previous)) throw new Error('Cette affectation est indisponible.')
        if (history.some(item => item.kind === kind && item.targetId === targetId && !item.end)) throw new Error('Cette affectation existe déjà.')
        const start = new Date().toISOString()
        if (previous) previous.end = start
        history.unshift({ id: crypto.randomUUID(), kind, targetId, label: target.label, start })
        assignments.set(id, history)
        log(actor, previous ? 'Modification d’affectation' : 'Ajout d’affectation', id)
      },
      removeAssignment(id, assignmentId) {
        requirePatient(id)
        const assignment = assignments.get(id)?.find(item => item.id === assignmentId && !item.end)
        if (!assignment) throw new Error('Affectation introuvable.')
        assignment.end = new Date().toISOString()
        log(actor, 'Retrait d’affectation', id)
      },
    }
  }

  function clinicalAccess(actor: Actor) {
    const list = () => {
      if (actor.role !== 'MEDECIN' || !listAccounts().some(item => item.id === actor.id && item.role === 'MEDECIN' && item.status === 'Actif')) {
        throw new Error('Accès refusé aux dossiers médicaux.')
      }
      return patients.flatMap(({ id, firstName, lastName }) => {
        const match = assignments.get(id)?.find(item => item.kind === 'doctor' && item.targetId === actor.id && !item.end)
        return match ? [{ id, firstName, lastName, assignedAt: match.start }] : []
      }).sort((a, b) => b.assignedAt.localeCompare(a.assignedAt))
    }
    return {
      list,
      require(id: string) {
        const patient = list().find(item => item.id === id)
        if (!patient) throw new Error('Accès refusé au dossier médical.')
        return { patient, assignments: (assignments.get(id) ?? []).map(item => ({ ...item })) }
      },
    }
  }

  return { forActor, clinicalAccess }
}

import assert from 'node:assert/strict'
import test from 'node:test'
import { createServer } from 'vite'

test('Le dossier clinique requiert une affectation active et les modifications sont réservées à leur auteur', async context => {
  const vite = await createServer({ server: { middlewareMode: true, ws: false } })
  context.after(() => vite.close())
  const { createSecurityStore } = await vite.ssrLoadModule('/src/mocks/security.ts')
  const { createPatientStore } = await vite.ssrLoadModule('/src/mocks/patients.ts')
  const { createRecordStore } = await vite.ssrLoadModule('/src/mocks/records.ts')
  const security = createSecurityStore()
  const sys = security.forActor({ role: 'ADMIN_SYS', id: 'demo-1-1' })
  const patients = createPatientStore(sys.accounts, security.log)
  const records = createRecordStore(patients, sys.accounts, security.log)
  const medic = records({ role: 'MEDECIN', id: 'demo-4-1' })
  const hospital = patients.forActor({ role: 'ADMIN_HOSP', id: 'demo-2-1' })
  for (const role of ['ADMIN_HOSP', 'ASSISTANT', 'ADMIN_SYS']) {
    await assert.rejects(records({ role, id: 'demo-4-1' }).read('PAT-2'), /Accès refusé/)
  }
  await assert.rejects(medic.read('PAT-1'), /Accès refusé/)
  const administrative = patients.forActor({ role: 'MEDECIN', id: 'demo-4-1' })
  assert.throws(() => administrative.list(), /Accès refusé/)
  assert.equal(medic.patients()[0].id, 'PAT-2')
  assert.deepEqual(medic.authoredActivity().map(item => item.id).sort(), ['ENT-2', 'ENT-3'])
  assert.throws(() => records({ role: 'ADMIN_HOSP', id: 'demo-4-1' }).authoredActivity(), /Accès refusé/)
  assert.equal((await medic.read('PAT-2')).entries.length, 2)
  assert.ok((await medic.read('PAT-2')).doctors.includes('Profil Démo 4.2'))
  assert.throws(() => medic.save('PAT-2', 'Diagnostic', 'Modifié', 'ENT-1'), /Seul l’auteur/)
  medic.save('PAT-2', 'Observation', 'Observation modifiée.', 'ENT-2')
  medic.save('PAT-2', 'Prescription', 'Prescription fictive.')
  assert.equal((await medic.read('PAT-2')).entries[0].kind, 'Prescription')
  const assignment = hospital.assignments('PAT-2').find(item => item.kind === 'doctor')
  hospital.removeAssignment('PAT-2', assignment.id)
  assert.ok(!medic.authoredActivity().some(item => item.patientId === 'PAT-2'))
  assert.ok(!medic.patients().some(item => item.id === 'PAT-2'))
  assert.throws(() => medic.save('PAT-2', 'Observation', 'Modification fictive', 'ENT-2'), /Accès refusé/)
  assert.ok(sys.audit().some(item => item.action === 'Consultation de dossier médical' && item.target === 'PAT-2'))
})

import assert from 'node:assert/strict'
import test from 'node:test'
import { createServer } from 'vite'

test('Le service administratif conserve l’historique des affectations et trace les modifications', async context => {
  const vite = await createServer({ server: { middlewareMode: true, ws: false } })
  context.after(() => vite.close())
  const { createPatientStore } = await vite.ssrLoadModule('/src/mocks/patients.ts')
  const { createSecurityStore } = await vite.ssrLoadModule('/src/mocks/security.ts')
  const security = createSecurityStore()
  const sys = security.forActor({ role: 'ADMIN_SYS', id: 'demo-1-1' })
  const hospital = createPatientStore(sys.accounts, security.log).forActor({ role: 'ADMIN_HOSP', id: 'demo-2-1' })
  assert.equal(hospital.list().length, 19)
  const input = { firstName: 'Patient', lastName: 'Test', birthDate: '1990-01-01', sex: 'Non renseigné', information: 'Synthétique' }
  const id = hospital.save(input)
  hospital.save({ ...input, information: 'Modifiée' }, id)
  assert.equal(hospital.list().find(patient => patient.id === id).information, 'Modifiée')
  hospital.assign(id, 'doctor', 'demo-4-1')
  const assignment = hospital.assignments(id)[0]
  assert.throws(() => hospital.assign(id, 'doctor', 'demo-4-1'), /existe déjà/)
  hospital.assign(id, 'doctor', 'demo-4-2', assignment.id)
  hospital.removeAssignment(id, hospital.assignments(id)[0].id)
  assert.ok(hospital.assignments(id).every(item => item.end))
  assert.equal(sys.audit()[0].action, 'Retrait d’affectation')
  assert.equal(sys.audit()[0].target, id)
})

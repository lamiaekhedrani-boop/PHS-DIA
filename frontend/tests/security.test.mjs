import assert from 'node:assert/strict'
import test from 'node:test'
import { createServer } from 'vite'

test('Les opérations de sécurité sont réservées au rôle système et restent simulées', async context => {
  const vite = await createServer({ server: { middlewareMode: true, ws: false } })
  context.after(() => vite.close())
  const { createSecurityStore } = await vite.ssrLoadModule('/src/mocks/security.ts')
  const store = createSecurityStore()
  for (const role of ['ADMIN_HOSP', 'ASSISTANT', 'MEDECIN']) {
    const forbidden = store.forActor({ role, id: 'demo' })
    assert.throws(() => forbidden.events(), /Accès refusé/)
    assert.throws(() => forbidden.setAccountStatus('demo-1-1', 'Désactivé'), /Accès refusé/)
  }
  const api = store.forActor({ role: 'ADMIN_SYS', id: 'demo-1-1' })
  api.saveAccount({ username: 'test', email: 'test@example.invalid', firstName: 'Profil', lastName: 'Test', role: 'ASSISTANT' })
  const created = api.accounts().find(item => item.username === 'test')
  api.saveAccount({ ...created, role: 'MEDECIN' }, created.id)
  api.setAccountStatus(created.id, 'Désactivé')
  assert.equal(api.accounts().find(item => item.id === created.id).status, 'Désactivé')
  api.setAccountStatus(created.id, 'Actif')
  api.acknowledge(api.alerts()[0].id)
  assert.ok(api.alerts()[0].handledAt)
  await assert.rejects(api.importDataset(new File(['invalide'], 'demo.csv')), /colonne/)
  await api.importDataset(new File(['connexions,is_anomaly\n1,0\n40,1\n'], 'demo.csv'))
  for (let run = 0; run < 3; run++) api.train(api.datasets()[0].id)
  api.decide(1, true)
  api.decide(2, true)
  api.decide(3, false)
  assert.deepEqual(api.models().map(item => item.status), ['Rejeté', 'Actif', 'Archivé'])
  assert.equal(api.audit()[0].action, 'Rejet de modèle')
})

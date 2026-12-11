import assert from 'node:assert/strict'
import console from 'node:console'
import { performance } from 'node:perf_hooks'

export async function verifySecurity({ api, base, admin, nonAdmins }) {
  const id = '00000000-0000-0000-0000-000000000001'
  const dates = 'since=2026-02-01T00:00:00Z&until=2026-02-02T00:00:00Z'
  const denied = [
    ['GET', '/users'], ['POST', '/users', { username: 'interdit' }],
    ['PUT', `/users/${id}/status`, { active: false }],
    ['GET', '/audit/integrity'], ['GET', '/audit/business'],
    ['GET', '/audit/authentication'], ['GET', '/audit/summary?' + dates],
    ['GET', '/audit/collection-status'], ['GET', '/alerts'], ['GET', '/alerts/' + id],
    ['PUT', `/alerts/${id}/acknowledge`], ['GET', '/ml/datasets'],
    ['GET', '/ml/datasets/synthetic.csv'], ['GET', '/ml/models'],
    ['POST', `/ml/datasets/${id}/train`], ['PUT', '/ml/models/0/decision', { approve: true }],
  ]
  for (const page of nonAdmins) {
    for (const [method, path, data] of denied) {
      // Des données valides sont requises pour isoler le contrôle du rôle.
      if (method === 'POST' && path === '/users') {
        const profile = { username: 'interdit', firstName: 'Compte', lastName: 'Recette', email: 'interdit@example.org', role: 'ASSISTANT' }
        assert.equal((await api(page, path, method, profile)).status(), 403)
      } else {
        assert.equal((await api(page, path, method, data)).status(), 403, path)
      }
    }
  }
  const users = await api(admin, '/users')
  assert.equal(users.status(), 200)
  assert.equal(users.headers()['cache-control'], 'no-store')
  const accounts = await users.json()
  const existing = accounts[0]
  const profile = { username: existing.username, firstName: 'Compte', lastName: 'Recette', email: 'test-doublon@example.org', role: 'ASSISTANT' }
  assert.equal((await api(admin, '/users', 'POST', profile)).status(), 409)
  assert.equal((await api(admin, '/users', 'POST', { ...profile, role: 'realm-admin' })).status(), 422)
  assert.equal((await api(admin, '/users', 'POST', { ...profile, permissions: ['manage-users'] })).status(), 422)
  assert.equal((await api(admin, '/ml/datasets', 'POST', { name: 'test.csv', content: '0'.repeat(2_000_001) })).status(), 422)
  assert.equal((await admin.request.get(base + '/iam/admin/')).status(), 404)
  assert.equal((await admin.request.get(base + '/iam/realms/master/.well-known/openid-configuration')).status(), 404)
  const absent = await admin.request.get(base + '/api/auth/me')
  assert.equal(absent.status(), 401)
  assert.equal(absent.headers()['cache-control'], 'no-store')
  const page = await admin.request.get(base)
  assert.equal(page.headers()['x-content-type-options'], 'nosniff')
  assert.equal(page.headers()['x-frame-options'], 'SAMEORIGIN')
  const foreign = await admin.request.get(base + '/api/auth/me', { headers: { Origin: 'https://example.org' } })
  assert.equal(foreign.headers()['access-control-allow-origin'], undefined)
  const measurements = []
  for (let i = 0; i < 10; i++) {
    const start = performance.now()
    const response = await api(nonAdmins[0], '/patients?paged=true&limit=8')
    assert.equal(response.status(), 200)
    const { total } = await response.json()
    measurements.push({ ms: Math.round(performance.now() - start), total })
  }
  console.log('LOT5_PATIENTS_METRICS', JSON.stringify(measurements))
  const integrity = await api(admin, '/audit/integrity')
  assert.equal((await integrity.json()).valid, true)
}

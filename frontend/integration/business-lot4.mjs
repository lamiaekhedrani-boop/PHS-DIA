import console from 'node:console'
import { performance } from 'node:perf_hooks'
import assert from 'node:assert/strict'
import process from 'node:process'

export async function verifyBusiness({ api, base, admin, hospital, assistant, otherAssistant, doctors, suffix }) {
  const [first, second, outsider] = doctors
  async function call(page, path, status = 200, method = 'GET', data) {
    const response = await api(page, path, method, data)
    assert.equal(response.status(), status, `${method} ${path}`)
    return status === 204 ? undefined : response.json()
  }
  const identity = page => call(page, '/auth/me')
  const assistantId = (await identity(assistant)).id
  const otherId = (await identity(otherAssistant)).id
  const physicians = await Promise.all(doctors.map(identity))
  const marker = `Recette-${suffix}`
  const input = { firstName: 'Patient', lastName: marker, birthDate: '1980-02-03', sex: 'Autre', information: 'Fixture administrative' }
  await assistant.goto(`${base}/#/patients?create=1`)
  await assistant.getByLabel('Prénom', { exact: true }).fill(input.firstName)
  await assistant.getByLabel('Nom', { exact: true }).fill(input.lastName)
  await assistant.getByLabel('Date de naissance').fill(input.birthDate)
  await assistant.getByLabel('Sexe').selectOption(input.sex)
  await assistant.getByLabel('Informations administratives').fill(input.information)
  await assistant.getByRole('button', { name: 'Enregistrer le dossier' }).click()
  await assistant.getByText('Dossier enregistré.', { exact: true }).waitFor()
  const collection = '/patients?paged=true&limit=1&search=' + marker
  const patient = (await call(assistant, collection)).items[0]
  assert.equal(patient.createdBy, assistantId)
  const path = `/patients/${patient.id}`
  const record = `/records/${patient.id}`
  const assign = `${path}/assignments`
  await call(assistant, '/patients', 422, 'POST', { ...input, createdBy: otherId })
  await call(assistant, '/patients', 422, 'POST', { ...input, birthDate: '2099-01-01' })
  const other = await call(otherAssistant, '/patients', 201, 'POST', input)
  const hosp = await call(hospital, '/patients', 201, 'POST', input)
  assert.equal(hosp.createdBy, (await identity(hospital)).id)
  assert.equal((await call(hospital, collection)).total, 3)
  const pageTwo = await call(hospital, collection + '&offset=1')
  assert.equal(pageTwo.total, 3)
  assert.notEqual(pageTwo.items[0].id, (await call(hospital, collection)).items[0].id)
  assert.deepEqual((await call(assistant, collection)).items.map(item => item.id), [patient.id])
  assert.equal((await call(otherAssistant, collection)).total, 1)
  assert.equal((await call(hospital, `/patients?paged=true&search=${patient.id}`)).total, 1)
  assert.ok((await call(hospital, '/patients?paged=true&search=Patient')).total >= 3)
  assert.deepEqual((await call(hospital, '/patients?paged=true&search=Inexistant-' + suffix)), { items: [], total: 0 })
  for (let count = 0; count < 6; count++) await call(hospital, '/patients', 201, 'POST', input)
  await hospital.setViewportSize({ width: 1280, height: 900 })
  await hospital.goto(`${base}/#/patients`)
  const search = hospital.getByLabel('Nom, prénom ou identifiant')
  await search.fill(marker)
  await hospital.getByText('Page 1 · 9 résultats', { exact: true }).waitFor()
  await hospital.getByRole('button', { name: 'Suivant', exact: true }).click()
  await hospital.getByText('Page 2 · 9 résultats', { exact: true }).waitFor()
  await search.fill(patient.id)
  await hospital.getByText('Page 1 · 1 résultats', { exact: true }).waitFor()
  if (process.env.PHS_BUSINESS_CAPTURE_DIR) {
    await hospital.screenshot({ path: process.env.PHS_BUSINESS_CAPTURE_DIR + '/administration.png', fullPage: true })
  }
  for (const page of [assistant, hospital]) {
    const update = await call(page, path, 200, 'PUT', { ...input, information: 'Révision administrative' })
    assert.equal(update.createdBy, assistantId)
  }
  assert.deepEqual(Object.keys(await call(hospital, path)).sort(), Object.keys(patient).sort())
  for (const [page, forbidden] of [[assistant, `/patients/${other.id}`], [otherAssistant, path]]) {
    await call(page, forbidden, 403)
    await call(page, forbidden, 403, 'PUT', input)
    await call(page, forbidden + '/assignments', 403)
    await call(page, forbidden + '/assignments', 403, 'POST', { kind: 'service', targetId: 'cardiologie' })
  }
  await call(admin, path, 403)
  await call(first, assign, 403, 'POST', { kind: 'doctor', targetId: physicians[0].id })
  for (const [kind, targetId] of [['service', 'inexistant'], ['doctor', otherId]]) {
    await call(hospital, assign, 422, 'POST', { kind, targetId })
  }
  const services = await call(assistant, '/assignment-targets/service')
  const [s1, s2, s3] = services
  const duplicate = await Promise.all([assistant, hospital].map(page =>
    api(page, assign, 'POST', { kind: 'service', targetId: s1.id })))
  assert.deepEqual(duplicate.map(response => response.status()).sort(), [201, 409])
  const service = await duplicate.find(response => response.status() === 201).json()
  await assistant.goto(`${base}/#/assignments?patient=${patient.id}`)
  await assistant.getByRole('heading', { name: 'Affectations', exact: true }).waitFor()
  await assistant.getByRole('heading', { name: 'Ajouter une affectation' }).waitFor()
  await assistant.locator('select').filter({ has: assistant.locator('option[value=service]') }).selectOption('service')
  await assistant.locator('select[name=target]').selectOption(s2.id)
  await assistant.getByRole('button', { name: 'Affecter', exact: true }).click()
  await assistant.getByText('Affectation enregistrée.', { exact: true }).waitFor()
  await call(hospital, assign, 409, 'POST', { kind: 'service', targetId: s2.id, previousId: service.id })
  assert.equal((await call(assistant, assign)).find(item => item.id === service.id).end, null)
  const replacement = await call(hospital, assign, 201, 'POST', { kind: 'service', targetId: s3.id, previousId: service.id })
  const assignments = []
  for (const physician of physicians.slice(0, 2)) {
    assignments.push(await call(assistant, assign, 201, 'POST', { kind: 'doctor', targetId: physician.id }))
  }
  await call(hospital, assign, 422, 'POST', { kind: 'service', targetId: s1.id, previousId: assignments[0].id })
  const history = await call(hospital, assign)
  assert.equal(history.filter(item => !item.end && item.kind === 'service').length, 2)
  assert.equal(history.filter(item => !item.end && item.kind === 'doctor').length, 2)
  assert.ok(Date.parse(history.find(item => item.id === service.id).end) >= Date.parse(service.start))
  assert.ok(replacement.start)
  assert.equal((await call(assistant, collection + '&assigned=true')).total, 1)
  for (const page of [admin, hospital, assistant, otherAssistant, outsider]) await call(page, record, 403)
  const newer = await call(hospital, `/patients/${hosp.id}/assignments`, 201, 'POST', { kind: 'doctor', targetId: physicians[0].id })
  const listed = await call(first, '/records/patients')
  assert.deepEqual(listed.slice(0, 2).map(item => item.id), [hosp.id, patient.id])
  assert.ok(newer.start)
  assert.deepEqual((await call(first, record)).entries, [])
  const diag = { kind: 'Diagnostic', content: '<b>Diagnostic synthétique Lot 4</b>' }
  const entry = await call(first, record + '/entries', 201, 'POST', diag)
  assert.equal(entry.authorId, physicians[0].id)
  await call(second, record + '/entries', 422, 'POST', { ...diag, authorId: physicians[0].id })
  await call(second, record + '/entries', 201, 'POST', { kind: 'Prescription', content: 'Prescription synthétique Lot 4' })
  await second.goto(`${base}/#/records?patient=${patient.id}`)
  await second.getByRole('heading', { name: 'Historique médical' }).waitFor()
  await second.getByRole('button', { name: 'Ajouter une entrée' }).click()
  await second.getByRole('dialog').locator('select[name=kind]').selectOption('Observation')
  await second.getByLabel('Contenu de l’entrée médicale').fill('Observation synthétique Lot 4')
  await second.getByRole('button', { name: 'Enregistrer l’entrée' }).click()
  await second.getByText('Observation synthétique Lot 4', { exact: true }).waitFor({ state: 'visible' })
  const own = second.getByRole('listitem').filter({ hasText: 'Observation synthétique Lot 4' })
  await own.getByRole('button', { name: 'Modifier' }).click()
  await second.getByLabel('Contenu de l’entrée médicale').fill('Observation synthétique révisée Lot 4')
  await second.getByRole('button', { name: 'Enregistrer l’entrée' }).click()
  await second.getByText('Observation synthétique révisée Lot 4', { exact: true }).waitFor()
  const foreignEntry = second.getByRole('listitem').filter({ hasText: diag.content })
  assert.equal(await foreignEntry.getByRole('button', { name: 'Modifier' }).count(), 0)
  assert.equal(await foreignEntry.locator('b').count(), 0)
  await call(second, record + '/entries/' + entry.id, 403, 'PUT', diag)
  await call(first, `/records/${hosp.id}/entries/${entry.id}`, 404, 'PUT', diag)
  const unknown = '00000000-0000-0000-0000-000000000001'
  await call(hospital, '/patients/' + unknown, 404)
  await call(first, '/records/' + unknown, 403)
  assert.equal((await hospital.request.get(base + '/api/patients')).status(), 401)
  assert.equal((await hospital.request.get(base + '/api' + record)).status(), 401)
  await first.goto(`${base}/#/records?patient=${patient.id}`)
  await first.getByText(diag.content, { exact: true }).waitFor()
  await first.getByRole('listitem').filter({ hasText: diag.content }).getByRole('button', { name: 'Modifier' }).click()
  await call(hospital, assign + '/' + assignments[0].id, 204, 'DELETE')
  await first.getByLabel('Contenu de l’entrée médicale').fill('Révision après retrait')
  await first.getByRole('button', { name: 'Enregistrer l’entrée' }).click()
  await first.getByRole('heading', { name: 'Dossier médical indisponible' }).waitFor()
  assert.equal(await first.getByText(diag.content, { exact: true }).count(), 0)
  assert.equal((await identity(first)).id, physicians[0].id)
  await call(first, record, 403)
  await call(first, record + '/entries/' + entry.id, 403, 'PUT', diag)
  assert.ok(!(await call(first, '/records/patients')).some(item => item.id === patient.id))
  if (process.env.PHS_LOT7_METRICS) {
    const times = []
    for (let attempt = 0; attempt < 10; attempt++) {
      const started = performance.now()
      await call(second, record)
      times.push(Math.round(performance.now() - started))
    }
    console.log('LOT7_RECORD_MS', JSON.stringify(times))
  }
  const shared = await call(second, record)
  assert.deepEqual(shared.entries.map(item => item.kind).sort(), ['Diagnostic', 'Observation', 'Prescription'])
  assert.equal(shared.doctors.length, 2)
  assert.equal(shared.services.length, 3)
  const audit = await call(admin, '/audit/business?paged=true&target=' + patient.id)
  for (const action of ['patient_cree', 'patient_modifie', 'affectation_creee', 'affectation_modifiee', 'affectation_retiree', 'dossier_medical_consulte', 'acces_refuse']) {
    assert.ok(audit.items.some(item => item.action === action), action)
  }
  const denied = await call(admin, '/audit/business?paged=true&result=Refusé&target=' + entry.id)
  assert.ok(denied.total >= 1)
  assert.ok(!JSON.stringify([audit, denied]).includes('synthétique Lot 4'))
  assert.equal((await call(admin, '/audit/integrity')).valid, true)
  if (process.env.PHS_BUSINESS_CAPTURE_DIR) {
    await second.setViewportSize({ width: 1280, height: 900 })
    await second.screenshot({ path: process.env.PHS_BUSINESS_CAPTURE_DIR + '/clinique.png', fullPage: true })
  }
}

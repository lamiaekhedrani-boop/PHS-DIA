import assert from 'node:assert/strict'
import { Buffer } from 'node:buffer'
import { createHmac, randomBytes } from 'node:crypto'
import process from 'node:process'
import test from 'node:test'
import { URL } from 'node:url'
import { chromium } from 'playwright'

const base = process.env.PHS_PUBLIC_ORIGIN || 'http://localhost:8080'
const admin = process.env.PHS_ADMIN_USERNAME
const password = process.env.PHS_ADMIN_PASSWORD

function totp(secret) {
  const alphabet = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ234567'
  const digits = secret.replace(/\s/g, '').toUpperCase().replace(/=+$/, '')
  assert.ok(/^[A-Z2-7]+$/.test(digits), 'Format du secret TOTP inattendu.')
  const bits = Array.from(digits, digit => alphabet.indexOf(digit).toString(2).padStart(5, '0')).join('')
  const key = Buffer.from((bits.match(/.{8}/g) ?? []).map(byte => Number.parseInt(byte, 2)))
  const counter = Buffer.alloc(8)
  counter.writeBigUInt64BE(BigInt(Math.floor(Date.now() / 30000)))
  const digest = createHmac('sha1', key).update(counter).digest()
  const offset = digest[digest.length - 1] & 15
  return String((digest.readUInt32BE(offset) & 0x7fffffff) % 1000000).padStart(6, '0')
}

async function fillSecret(field, secret) {
  await field.waitFor()
  try {
    await field.fill(secret)
  } catch {
    throw new Error('La saisie du champ confidentiel a échoué.')
  }
}

async function login(page, username, initialPassword, requiresMfa) {
  await page.goto(base)
  await page.locator('#username').waitFor()
  const authorization = new URL(page.url())
  assert.equal(authorization.searchParams.get('response_type'), 'code')
  assert.equal(authorization.searchParams.get('code_challenge_method'), 'S256')
  assert.ok(authorization.searchParams.get('code_challenge'))
  await page.locator('#username').fill(username)
  await fillSecret(page.locator('#password'), initialPassword)
  await page.locator('#kc-login').click()
  const newPassword = page.locator('#password-new')
  const enrollment = page.locator('#kc-totp-secret-key')
  const enrollmentLink = page.locator('#mode-manual')
  const dashboard = page.getByRole('heading', { name: /Supervision de la sécurité|Tableau de bord hospitalier|Mon tableau de bord administratif|Tableau de bord médical/ })
  let enrolled = false
  for (let step = 0; step < 4; step++) {
    await newPassword.or(enrollment).or(enrollmentLink).or(dashboard).first().waitFor()
    if (await dashboard.isVisible()) break
    if (await newPassword.isVisible()) {
      const replacement = `N1!${randomBytes(24).toString('hex')}`
      await fillSecret(newPassword, replacement)
      await fillSecret(page.locator('#password-confirm'), replacement)
      await page.locator('form input[type=submit], form button[type=submit]').first().click()
    } else {
      if (await enrollmentLink.isVisible()) await enrollmentLink.click()
      const secret = await enrollment.innerText()
      await fillSecret(page.locator('#totp'), totp(secret))
      const label = page.locator('#userLabel')
      if (await label.isVisible()) await label.fill('Test local')
      await page.locator('form input[type=submit], form button[type=submit]').first().click()
      enrolled = true
    }
  }
  await dashboard.waitFor()
  assert.equal(enrolled, requiresMfa)
}

test('La pile réelle applique OIDC, TOTP, RBAC et le cycle de vie des comptes', { timeout: 90000 }, async context => {
  assert.ok(admin && password, 'Fournissez les identifiants initiaux d’une pile de test neuve.')
  const browser = await chromium.launch({ channel: 'chromium' })
  context.after(() => browser.close())
  async function verifyDashboard(page, title, role) {
    await page.getByRole('heading', { name: title, exact: true }).waitFor()
    await page.setViewportSize({ width: 320, height: 900 })
    await noOverflow(page)
    if (process.env.PHS_DIA_CAPTURE_DIR) {
      await page.setViewportSize({ width: 1280, height: 900 })
      await page.screenshot({ path: `${process.env.PHS_DIA_CAPTURE_DIR}/${role}.png`, fullPage: true })
      await page.setViewportSize({ width: 320, height: 900 })
    }
  }
  const adminPage = await browser.newPage({ viewport: { width: 320, height: 900 } })
  const tokens = new WeakMap()
  function observeToken(page) {
    page.on('response', async response => {
      if (response.url().endsWith('/protocol/openid-connect/token') && response.ok()) {
        tokens.set(page, (await response.json()).access_token)
      }
    })
  }
  async function api(page, path, method = 'GET', data) {
    const token = tokens.get(page)
    assert.ok(token, 'Un jeton OIDC doit avoir été émis.')
    return page.request.fetch(`${base}/api${path}`, {
      method, data, headers: { Authorization: `Bearer ${token}` },
    })
  }
  async function noOverflow(page) {
    const { width, scroll } = await page.evaluate(`({
      width: document.documentElement.clientWidth, scroll: document.documentElement.scrollWidth,
    })`)
    assert.equal(width, 320)
    assert.ok(scroll <= width, `Débordement horizontal : ${scroll}px pour ${width}px`)
  }

  assert.equal((await adminPage.request.get(`${base}/health`)).status(), 200)
  assert.equal((await adminPage.request.get(`${base}/api/users`)).status(), 401)
  observeToken(adminPage)
  await login(adminPage, admin, password, true)
  await verifyDashboard(adminPage, 'Supervision de la sécurité', 'ADMIN_SYS')
  await noOverflow(adminPage)
  await adminPage.getByRole('button', { name: 'Ouvrir la navigation', exact: true }).click()
  await adminPage.getByRole('navigation', { name: 'Espace métier' }).getByRole('link', { name: 'Comptes', exact: true }).click()
  await adminPage.getByRole('heading', { name: 'Comptes utilisateurs' }).waitFor()
  await adminPage.getByRole('cell', { name: admin, exact: true }).waitFor()
  for (const colorScheme of ['light', 'dark']) {
    await adminPage.emulateMedia({ colorScheme })
    await noOverflow(adminPage)
  }
  await adminPage.getByRole('button', { name: 'Créer un compte' }).click()
  await noOverflow(adminPage)

  const suffix = randomBytes(6).toString('hex')
  const assistant = { username: `assistant-${suffix}`, email: `assistant-${suffix}@example.org`, firstName: 'Ariane', lastName: 'Test', role: 'ASSISTANT' }
  await adminPage.getByLabel('Identifiant').fill(assistant.username)
  await adminPage.getByLabel('Adresse e-mail').fill(assistant.email)
  await adminPage.getByLabel('Prénom').fill(assistant.firstName)
  await adminPage.getByLabel('Nom', { exact: true }).fill(assistant.lastName)
  await adminPage.getByRole('button', { name: 'Enregistrer le compte' }).click()
  const temporaryPassword = await adminPage.getByRole('textbox', { name: 'Mot de passe temporaire' }).inputValue()
  await noOverflow(adminPage)
  await adminPage.getByRole('button', { name: 'Terminer' }).click()
  const list = await api(adminPage, '/users')
  assert.equal(list.status(), 200)
  const created = (await list.json()).find(user => user.username === assistant.username)
  assert.ok(created)

  const assistantPage = await browser.newPage()
  observeToken(assistantPage)
  await login(assistantPage, assistant.username, temporaryPassword, false)
  await verifyDashboard(assistantPage, 'Mon tableau de bord administratif', 'ASSISTANT')
  assert.equal((await api(assistantPage, '/users')).status(), 403)
  await assistantPage.goto(`${base}/#/users`)
  await assistantPage.getByRole('heading', { name: 'Page indisponible' }).waitFor()

  assert.equal((await api(adminPage, `/users/${created.id}/status`, 'PUT', { active: false })).status(), 200)
  assert.equal((await api(assistantPage, '/auth/me')).status(), 401)
  assert.equal((await api(adminPage, `/users/${created.id}/status`, 'PUT', { active: true })).status(), 200)
  assert.equal((await api(assistantPage, '/auth/me')).status(), 401)
  assert.equal((await api(adminPage, `/users/${created.id}`, 'PUT', { ...assistant, firstName: 'Ariane bis', role: 'MEDECIN' })).status(), 200)

  const hospital = { ...assistant, username: `hopital-${suffix}`, email: `hopital-${suffix}@example.org`, role: 'ADMIN_HOSP' }
  const hospitalCreation = await api(adminPage, '/users', 'POST', hospital)
  assert.equal(hospitalCreation.status(), 201)
  const hospitalPage = await browser.newPage()
  observeToken(hospitalPage)
  await login(hospitalPage, hospital.username, (await hospitalCreation.json()).temporaryPassword, true)
  assert.equal((await api(hospitalPage, '/users')).status(), 403)
  await verifyDashboard(hospitalPage, 'Tableau de bord hospitalier', 'ADMIN_HOSP')

  const doctor = { ...assistant, username: `medecin-${suffix}`, email: `medecin-${suffix}@example.org`, role: 'MEDECIN' }
  const doctorCreation = await api(adminPage, '/users', 'POST', doctor)
  assert.equal(doctorCreation.status(), 201)
  const doctorPage = await browser.newPage()
  observeToken(doctorPage)
  await login(doctorPage, doctor.username, (await doctorCreation.json()).temporaryPassword, false)
  assert.equal((await api(doctorPage, '/users')).status(), 403)
  await verifyDashboard(doctorPage, 'Tableau de bord médical', 'MEDECIN')
  if (process.env.PHS_TEST_BUSINESS === '1') {
    const input = { firstName: 'Dossier', lastName: 'Synthétique', birthDate: '1980-01-01', sex: 'Autre', information: '' }
    const creation = await api(hospitalPage, '/patients', 'POST', input)
    assert.equal(creation.status(), 201)
    const patient = await creation.json()
    const path = `/patients/${patient.id}`
    assert.equal((await api(assistantPage, path)).status(), 401)
    assert.equal((await api(adminPage, path)).status(), 403)
    assert.equal((await api(doctorPage, path)).status(), 403)
    assert.equal((await api(doctorPage, `/records/${patient.id}`)).status(), 403)
    const physician = await (await api(doctorPage, '/auth/me')).json()
    const appointment = await api(hospitalPage, `${path}/assignments`, 'POST', { kind: 'doctor', targetId: physician.id })
    assert.equal(appointment.status(), 201)
    const assignment = await appointment.json()
    const record = `/records/${patient.id}`
    const entry = { kind: 'Observation', content: 'Entrée de démonstration synthétique' }
    const entryCreation = await api(doctorPage, `${record}/entries`, 'POST', entry)
    assert.equal(entryCreation.status(), 201)
    const persisted = await entryCreation.json()
    assert.equal((await api(hospitalPage, record)).status(), 403)
    assert.equal((await api(doctorPage, `${record}/entries/${persisted.id}`, 'PUT', { ...entry, content: 'Observation vérifiée' })).status(), 200)
    assert.equal((await (await api(doctorPage, record)).json()).entries[0].content, 'Observation vérifiée')
    assert.equal((await api(hospitalPage, `${path}/assignments/${assignment.id}`, 'DELETE')).status(), 204)
    assert.equal((await api(doctorPage, record)).status(), 403)
    assert.equal((await (await api(adminPage, '/audit/integrity')).json()).valid, true)
    const dataset = await api(adminPage, '/ml/datasets/synthetic.csv')
    assert.equal(dataset.status(), 200)
    const imported = await api(adminPage, '/ml/datasets', 'POST', { name: 'synthetique.csv', content: await dataset.text() })
    assert.equal(imported.status(), 201)
    const datasetId = (await imported.json()).id
    const trained = await api(adminPage, `/ml/datasets/${datasetId}/train`, 'POST')
    assert.equal(trained.status(), 201)
    const version = (await trained.json()).version
    assert.equal((await api(doctorPage, '/ml/models')).status(), 403)
    assert.equal((await api(adminPage, `/ml/models/${version}/decision`, 'PUT', { approve: true })).status(), 204)
    const model = (await (await api(adminPage, '/ml/models')).json()).find(item => item.version === version)
    assert.equal(model.status, 'Actif')
    assert.ok(model.train >= 0 && model.train <= 1)
    assert.ok(model.test >= 0 && model.test <= 1)
    assert.equal((await api(adminPage, '/alerts')).status(), 200)

  }



  await adminPage.locator('summary[aria-label^="Menu du profil"]').click()
  await adminPage.getByRole('link', { name: 'Déconnexion' }).click()
  await adminPage.getByRole('button', { name: 'Se connecter' }).waitFor()
  assert.equal((await api(adminPage, '/auth/me')).status(), 401)
})

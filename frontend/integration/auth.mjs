import assert from 'node:assert/strict'
import console from 'node:console'
import { Buffer } from 'node:buffer'
import { createHmac, randomBytes } from 'node:crypto'
import process from 'node:process'
import { performance } from 'node:perf_hooks'
import test from 'node:test'
import { setTimeout as delay } from 'node:timers/promises'
import { URL, URLSearchParams } from 'node:url'
import { chromium } from 'playwright'
import { verifyBusiness } from './business-lot4.mjs'
import { verifySecurity } from './security-lot5.mjs'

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

let capturedLogin = false

async function captureReview(page, label) {
  for (const width of [320, 768, 1440]) {
    await page.setViewportSize({ width, height: 950 })
    for (const colorScheme of ['light', 'dark']) {
      await page.emulateMedia({ colorScheme })
      const fits = await page.evaluate('document.documentElement.scrollWidth <= document.documentElement.clientWidth')
      assert.ok(fits, `Débordement de ${label} · ${width}px · ${colorScheme}`)
      if (width === 1440) await page.screenshot({ path: `${process.env.PHS_UI_REVIEW_DIR}/${label}-${colorScheme}.png`, fullPage: true })
    }
  }
  await page.emulateMedia({ colorScheme: 'light' })
  await page.setViewportSize({ width: 320, height: 900 })
}

async function login(page, username, initialPassword, requiresMfa, existingOtp) {
  await page.goto(base)
  await page.locator('#username').waitFor()
  if (process.env.PHS_UI_REVIEW_DIR && !capturedLogin) {
    await page.locator('link[href$="/css/phs-dia.css"]').waitFor({ state: 'attached' })
    await page.waitForFunction("Boolean(getComputedStyle(document.documentElement).getPropertyValue('--phs-action'))")
    await captureReview(page, 'keycloak')
    capturedLogin = true
  }
  const authorization = new URL(page.url())
  assert.equal(authorization.searchParams.get('response_type'), 'code')
  assert.equal(authorization.searchParams.get('code_challenge_method'), 'S256')
  assert.ok(authorization.searchParams.get('code_challenge'))
  await page.locator('#username').fill(username)
  await fillSecret(page.locator('#password'), initialPassword)
  const submittedAt = performance.now()
  await page.locator('#kc-login').click()
  const newPassword = page.locator('#password-new')
  const otp = page.locator('#otp')
  let updatedPassword
  let enrolledSecret
  let verifiedOtp = false
  const enrollment = page.locator('#kc-totp-secret-key')
  const enrollmentLink = page.locator('#mode-manual')
  const dashboard = page.getByRole('heading', { name: /Supervision de la sécurité|Tableau de bord hospitalier|Mon tableau de bord administratif|Tableau de bord médical/ })
  let enrolled = false
  for (let step = 0; step < 4; step++) {
    await newPassword.or(enrollment).or(enrollmentLink).or(otp).or(dashboard).first().waitFor()
    if (await dashboard.isVisible()) break
    if (await newPassword.isVisible()) {
      const replacement = `N1!${randomBytes(24).toString('hex')}`
      updatedPassword = replacement
      await fillSecret(newPassword, replacement)
      await fillSecret(page.locator('#password-confirm'), replacement)
      await page.locator('form input[type=submit], form button[type=submit]').first().click()
    } else if (await otp.isVisible()) {
      assert.ok(existingOtp, 'Un code TOTP déjà enrôlé est attendu dans cette recette.')
      await fillSecret(otp, totp(existingOtp))
      await page.locator('form input[type=submit], form button[type=submit]').first().click()
      verifiedOtp = true
    } else {
      if (await enrollmentLink.isVisible()) await enrollmentLink.click()
      const secret = await enrollment.innerText()
      enrolledSecret = secret
      await fillSecret(page.locator('#totp'), totp(secret))
      const label = page.locator('#userLabel')
      if (await label.isVisible()) await label.fill('Test local')
      await page.locator('form input[type=submit], form button[type=submit]').first().click()
      enrolled = true
    }
  }
  await dashboard.waitFor()
  assert.equal(enrolled || verifiedOtp, requiresMfa)
  assert.equal(verifiedOtp, Boolean(existingOtp))
  if (process.env.PHS_LOT7_METRICS && existingOtp) console.log("LOT7_EXISTING_OTP_TO_DASHBOARD_MS", Math.round(performance.now() - submittedAt))
  return { updatedPassword, enrolledSecret }
}

test('La pile réelle applique OIDC, TOTP, RBAC et le cycle de vie des comptes', { timeout: (process.env.PHS_TEST_DETECTION_ML === '1' || process.env.PHS_TEST_BUSINESS_LOT4 === '1') ? 220000 : (process.env.PHS_TEST_AUDIT === '1' || process.env.PHS_TEST_SECURITY_VIEWS === '1') ? 180000 : 90000 }, async context => {
  assert.ok(admin && password, 'Fournissez les identifiants initiaux d’une pile de test neuve.')
  const certificate = process.env.PHS_TEST_CERTIFICATE_SPKI
  const browser = await chromium.launch({
    channel: 'chromium',
    ...(certificate ? { args: [`--ignore-certificate-errors-spki-list=${certificate}`] } : {}),
  })
  context.after(() => browser.close())
  async function verifyDashboard(page, title, role) {
    await page.getByRole('heading', { name: title, exact: true }).waitFor()
    if (process.env.PHS_LOT7_METRICS) {
      const start = performance.now()
      await page.reload()
      await page.getByRole('heading', { name: title, exact: true }).waitFor()
      if (role === 'ADMIN_SYS') await page.getByRole('heading', { name: 'Activité d’authentification (UTC)' }).waitFor()
      if (role === 'ADMIN_HOSP' || role === 'ASSISTANT') {
        await page.getByRole('status').filter({ hasText: 'Chargement du tableau de bord' }).waitFor({ state: 'hidden' })
      }
      if (role === 'MEDECIN') await page.getByRole('img', { name: /courbe|activité/i }).waitFor()
      console.log('LOT7_DASHBOARD_RELOAD_MS', role, Math.round(performance.now() - start))
    }
    await page.setViewportSize({ width: 320, height: 900 })
    await noOverflow(page)
    if (process.env.PHS_UI_REVIEW_DIR) {
      if (role === 'ADMIN_SYS') await page.getByRole('heading', { name: 'Activité d’authentification (UTC)' }).waitFor()
      if (role === 'ADMIN_HOSP' || role === 'ASSISTANT') await page.getByRole('status').filter({ hasText: 'Chargement du tableau de bord' }).waitFor({ state: 'hidden' })
      await captureReview(page, role)
    }
    if (process.env.PHS_DIA_CAPTURE_DIR) {
      await page.setViewportSize({ width: 1280, height: 900 })
      await page.screenshot({ path: `${process.env.PHS_DIA_CAPTURE_DIR}/${role}.png`, fullPage: true })
      await page.setViewportSize({ width: 320, height: 900 })
    }
  }
  async function verifyRestoration(page) {
    const route = '/#/profile'
    const profile = page.getByRole('heading', { name: 'Mon compte', exact: true })
    await page.goto(base + route)
    await profile.waitFor()
    for (let attempt = 0; attempt < 2; attempt++) {
      await page.reload()
      await profile.waitFor()
      assert.equal(new URL(page.url()).hash, '#/profile')
    }
    const sibling = await page.context().newPage()
    await sibling.goto(base + route)
    await sibling.getByRole('heading', { name: 'Mon compte', exact: true }).waitFor()
    assert.equal(new URL(sibling.url()).hash, '#/profile')
    for (const current of [page, sibling]) {
      const persisted = await current.evaluate(`(() => {
        const values = [...Object.values(localStorage), ...Object.values(sessionStorage)]
        return values.some(value => /(?:access_token|refresh_token|id_token|eyJ[\\w-]+\\.eyJ[\\w-]+\\.)/.test(value))
      })()`)
      assert.equal(persisted, false)
    }
    if (process.env.PHS_TEST_SHORT_TOKEN === '1') {
      await page.bringToFront()
      await page.waitForTimeout(7000)
      const refreshed = page.waitForResponse(response => response.ok()
        && new URL(response.url()).pathname.endsWith('/protocol/openid-connect/token')
        && new URLSearchParams(response.request().postData() ?? '').get('grant_type') === 'refresh_token',
      { timeout: 12_000 })
      await page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
      await refreshed
      await profile.waitFor()
    }
    const cookies = await page.context().cookies(base + '/iam/realms/phs-dia/')
    const identity = cookies.find(cookie => cookie.name === 'KEYCLOAK_IDENTITY')
    assert.ok(identity?.httpOnly, 'Le cookie SSO d’identité doit être HttpOnly.')
    if (base.startsWith('https:')) assert.equal(identity.secure, true)
    assert.ok(['Lax', 'Strict', 'None'].includes(identity.sameSite))
    return sibling
  }
  const adminPage = await (await browser.newContext({ viewport: { width: 320, height: 900 } })).newPage()
  const tokens = new WeakMap()
  function observeToken(page) {
    page.on('response', async response => {
      if (response.url().endsWith('/protocol/openid-connect/token') && response.ok()) {
        tokens.set(page, (await response.json()).access_token)
      }
    })
  }
  async function api(page, path, method = 'GET', data) {
    let token = tokens.get(page)
    if (token && process.env.PHS_TEST_SHORT_TOKEN === '1') {
      const expiry = JSON.parse(Buffer.from(token.split('.')[1], 'base64url').toString()).exp
      if (expiry - Date.now() / 1000 < 8 && await page.locator('summary[aria-label^="Menu du profil"]').count()) {
        const verified = page.waitForResponse(response => new URL(response.url()).pathname === '/api/auth/me')
        await page.bringToFront()
        await page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
        await verified
        token = tokens.get(page)
      }
    }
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
  const existingAdminOtp = process.env.PHS_TEST_PRESERVE_EXISTING_ADMIN === '1'
    ? process.env.PHS_ADMIN_TOTP : undefined
  const firstLogin = await login(adminPage, admin, password, true, existingAdminOtp)
  if (process.env.PHS_TEST_EXPECTED_KID) {
    const token = tokens.get(adminPage)
    assert.ok(token)
    const header = JSON.parse(Buffer.from(token.split('.')[0], 'base64url').toString())
    assert.equal(header.kid, process.env.PHS_TEST_EXPECTED_KID)
    assert.equal((await api(adminPage, '/auth/me')).status(), 200)
    console.log('LOT7_EXPECTED_JWKS 200')
    return
  }
  const sessionProbe = process.env.PHS_TEST_SESSION_LOT7
  if (sessionProbe) {
    const original = tokens.get(adminPage)
    assert.ok(original)
    const token = JSON.parse(Buffer.from(original.split('.')[1], 'base64url').toString())
    const read = (page, value) => page.request.get(`${base}/api/auth/me`, {
      headers: { Authorization: `Bearer ${value}` },
    })
    assert.equal((await read(adminPage, original)).status(), 200)
    assert.ok(token.exp - token.iat <= 20, 'Utiliser les durées courtes du realm de recette.')
    if (sessionProbe === 'renew') {
      await delay(Math.max(0, (token.exp + 1) * 1000 - Date.now()))
      assert.equal((await read(adminPage, original)).status(), 401)
      const refreshed = adminPage.waitForResponse(response => response.ok() &&
        response.url().endsWith('/protocol/openid-connect/token') &&
        new URLSearchParams(response.request().postData() ?? '').get('grant_type') === 'refresh_token')
      await adminPage.bringToFront()
      await adminPage.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
      const fresh = (await (await refreshed).json()).access_token
      assert.ok(fresh !== original, 'Le jeton renouvelé est distinct du jeton expiré.')
      assert.equal((await read(adminPage, fresh)).status(), 200)
      console.log('LOT7_ACCESS_RENEWAL 200 401 200')
      assert.ok(firstLogin.updatedPassword && firstLogin.enrolledSecret)
      // La connexion suivante emploie un autre code temporel que celui de l’enrôlement.
      await delay(31_000 - Date.now() % 30_000)
      const relogin = await (await browser.newContext()).newPage()
      observeToken(relogin)
      await login(relogin, admin, firstLogin.updatedPassword, false, firstLogin.enrolledSecret)
      assert.equal((await api(relogin, '/auth/me')).status(), 200)
      console.log('LOT7_EXISTING_OTP 200')
    } else {
      assert.ok(['idle', 'max'].includes(sessionProbe))
      await delay(16_000)
      await adminPage.bringToFront()
      await adminPage.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
      await adminPage.getByRole('button', { name: 'Se connecter' }).waitFor()
      assert.equal((await read(adminPage, original)).status(), 401)
      console.log(`LOT7_SESSION_${sessionProbe.toUpperCase()} 401 / accès protégé`)
    }
    return
  }
  if (process.env.PHS_TEST_SESSION_MAX_SECONDS) {
    // Pile dédiée : le délai est appliqué par Keycloak, pas par une horloge simulée.
    const seconds = Number(process.env.PHS_TEST_SESSION_MAX_SECONDS)
    assert.ok(Number.isInteger(seconds) && seconds > 0 && seconds <= 45)
    await adminPage.waitForTimeout((seconds + 2) * 1000)
    await adminPage.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    await adminPage.getByRole('button', { name: 'Se connecter' }).waitFor()
    assert.equal((await api(adminPage, '/auth/me')).status(), 401)
    return
  }

  await verifyDashboard(adminPage, 'Supervision de la sécurité', 'ADMIN_SYS')
  const adminSibling = await verifyRestoration(adminPage)
  await noOverflow(adminPage)
  await adminPage.getByRole('button', { name: 'Ouvrir la navigation', exact: true }).click()
  await adminPage.getByRole('navigation', { name: 'Espace métier' }).getByRole('link', { name: 'Comptes', exact: true }).click()
  await adminPage.getByRole('heading', { name: 'Comptes utilisateurs' }).waitFor()
  await adminPage.getByLabel('Rechercher un compte').fill(admin)
  await adminPage.getByRole('cell', { name: admin, exact: true }).waitFor()
  if (process.env.PHS_UI_REVIEW_DIR) {
    const actions = adminPage.getByRole('button', { name: `Actions pour ${admin}`, exact: true })
    await actions.press('Enter')
    const edit = adminPage.getByRole('button', { name: 'Modifier', exact: true })
    await edit.waitFor()
    await adminPage.keyboard.press('Tab')
    assert.equal(await edit.evaluate(button => button.matches(':focus-visible')), true)
    await adminPage.keyboard.press('Escape')
    await edit.waitFor({ state: 'hidden' })
    assert.equal(await actions.evaluate(button => button.matches(':focus')), true)
  }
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

  const assistantPage = await (await browser.newContext()).newPage()
  observeToken(assistantPage)
  await login(assistantPage, assistant.username, temporaryPassword, false)
  await verifyDashboard(assistantPage, 'Mon tableau de bord administratif', 'ASSISTANT')
  await (await verifyRestoration(assistantPage)).close()
  assert.equal((await api(assistantPage, '/users')).status(), 403)
  if (process.env.PHS_TEST_SECURITY_LOT5 === '1') {
    for (const path of ['/audit/business', '/alerts', '/ml/models']) {
      assert.equal((await api(assistantPage, path)).status(), 403)
    }
  }
  await assistantPage.goto(`${base}/#/users`)
  await assistantPage.getByRole('heading', { name: 'Page indisponible' }).waitFor()

  const oldAlert = '00000000-0000-0000-0000-000000000bb8'
  async function denySecurity(page) {
    for (const path of ['/audit/authentication', '/audit/business', '/audit/summary', '/audit/integrity', '/audit/collection-status', '/alerts', `/alerts/${oldAlert}`]) {
      assert.equal((await api(page, path)).status(), 403, path)
    }
    assert.equal((await api(page, `/alerts/${oldAlert}/acknowledge`, 'PUT')).status(), 403)
  }
  if (process.env.PHS_TEST_SECURITY_VIEWS === '1') await denySecurity(assistantPage)

  assert.equal((await api(adminPage, `/users/${created.id}/status`, 'PUT', { active: false })).status(), 200)
  const disabledAt = performance.now()
  assert.equal((await api(assistantPage, '/auth/me')).status(), 401)
  if (process.env.PHS_TEST_SECURITY_LOT5 === '1') console.log('LOT5_DISABLE_REFUSAL_MS', Math.round(performance.now() - disabledAt))
  assert.equal((await api(adminPage, `/users/${created.id}/status`, 'PUT', { active: true })).status(), 200)
  assert.equal((await api(assistantPage, '/auth/me')).status(), 401)
  assert.equal((await api(adminPage, `/users/${created.id}`, 'PUT', { ...assistant, firstName: 'Ariane bis', role: 'MEDECIN' })).status(), 200)

  const hospital = { ...assistant, username: `hopital-${suffix}`, email: `hopital-${suffix}@example.org`, role: 'ADMIN_HOSP' }
  const hospitalCreation = await api(adminPage, '/users', 'POST', hospital)
  assert.equal(hospitalCreation.status(), 201)
  const hospitalPage = await (await browser.newContext()).newPage()
  observeToken(hospitalPage)
  await login(hospitalPage, hospital.username, (await hospitalCreation.json()).temporaryPassword, true)
  assert.equal((await api(hospitalPage, '/users')).status(), 403)
  await verifyDashboard(hospitalPage, 'Tableau de bord hospitalier', 'ADMIN_HOSP')
  await (await verifyRestoration(hospitalPage)).close()

  const doctor = { ...assistant, username: `medecin-${suffix}`, email: `medecin-${suffix}@example.org`, role: 'MEDECIN' }
  const doctorCreation = await api(adminPage, '/users', 'POST', doctor)
  assert.equal(doctorCreation.status(), 201)
  const doctorPage = await (await browser.newContext()).newPage()
  observeToken(doctorPage)
  await login(doctorPage, doctor.username, (await doctorCreation.json()).temporaryPassword, false)
  assert.equal((await api(doctorPage, '/users')).status(), 403)
  await verifyDashboard(doctorPage, 'Tableau de bord médical', 'MEDECIN')
  await (await verifyRestoration(doctorPage)).close()
  if (process.env.PHS_TEST_SECURITY_VIEWS === '1') {
    await denySecurity(hospitalPage)
    await denySecurity(doctorPage)
    const auth = '/audit/authentication'
    const dates = 'since=2026-02-01T00:00:00Z&until=2026-02-14T00:00:00Z'
    const paged = `paged=true&limit=8&${dates}`
    async function read(path) {
      const response = await api(adminPage, path)
      assert.equal(response.status(), 200, path)
      return response.json()
    }
    const first = await read(`${auth}?${paged}`)
    const second = await read(`${auth}?${paged}&offset=8`)
    assert.equal(first.total, 25)
    assert.deepEqual(first.items.slice(0, 3).map(item => item.id), ['lot3-event-24', 'lot3-event-23', 'lot3-event-22'])
    assert.equal(new Set([...first.items, ...second.items].map(item => item.id)).size, 16)
    assert.ok(first.items.every(item => !('token' in item) && !('password' in item)))
    const old = await read(`${auth}?paged=true&user=lot1-admin&kind=LOGIN_ERROR&result=Refusé&ip=192.0.2.101&${dates}`)
    assert.deepEqual(old.items.map(item => item.id), ['lot3-event-00'])
    const bounded = await read(`${auth}?paged=true&since=2026-02-01T00:00:00Z&until=2026-02-02T00:00:00Z`)
    assert.equal(bounded.total, 2)
    assert.deepEqual(await read(`${auth}?paged=true&user=inexistant-lot3&${dates}`), { items: [], total: 0 })
    for (const bad of ['limit=0', 'limit=1001', 'offset=-1', 'ip=invalid', 'result=invalid',
      'since=2026-02-01T00:00:00', 'since=2026-02-03T00:00:00Z&until=2026-02-02T00:00:00Z']) {
      assert.equal((await api(adminPage, `${auth}?${bad}`)).status(), 422, bad)
    }
    const alerts = await read(`/alerts?${paged}`)
    assert.equal(alerts.total, 26)
    assert.ok(alerts.items.every(item => item.id !== oldAlert))
    assert.equal((await read(`/alerts?paged=true&origin=ml&severity=Moyenne&${dates}`)).total, 1)
    assert.equal((await api(adminPage, '/alerts/00000000-0000-0000-0000-000000000001')).status(), 404)
    const detail = await read(`/alerts/${oldAlert}`)
    assert.equal(detail.modelVersion, 3)
    assert.equal(detail.threshold, 0)
    assert.equal(detail.score, 0.125)
    assert.equal(detail.detectors.length, 2)
    await adminPage.setViewportSize({ width: 1280, height: 900 })
    await adminPage.goto(`${base}/#/auth`)
    await adminPage.getByRole('button', { name: 'Suivant', exact: true }).click()
    await adminPage.getByText(/Page 2 sur/).waitFor()
    await adminPage.getByRole('button', { name: 'Précédent', exact: true }).click()
    await adminPage.getByText(/Page 1 sur/).waitFor()
    await adminPage.getByLabel('Utilisateur', { exact: true }).fill('inexistant-lot3')
    await adminPage.getByRole('button', { name: 'Appliquer les filtres' }).click()
    await adminPage.getByText('Aucun résultat.', { exact: true }).waitFor()
    await adminPage.getByRole('button', { name: 'Réinitialiser' }).click()
    await adminPage.getByText(/Page 1 sur/).waitFor()
    await adminPage.setViewportSize({ width: 320, height: 900 })
    for (const colorScheme of ['light', 'dark']) {
      await adminPage.emulateMedia({ colorScheme })
      await noOverflow(adminPage)
    }
    await adminPage.setViewportSize({ width: 1280, height: 900 })
    await adminPage.getByLabel('Utilisateur', { exact: true }).fill('lot1-admin')
    await adminPage.getByLabel('Adresse IP', { exact: true }).fill('192.0.2.101')
    await adminPage.getByRole('button', { name: 'Appliquer les filtres' }).click()
    await adminPage.getByText('Page 1 sur 1 · 1 résultats').waitFor()
    await adminPage.goto(`${base}/#/alerts?alert=${oldAlert}`)
    const dialog = adminPage.getByRole('dialog')
    await dialog.getByText('Règle et Isolation Forest').waitFor()
    if (process.env.PHS_TEST_SECURITY_CAPTURE_DIR) {
      await adminPage.screenshot({ path: `${process.env.PHS_TEST_SECURITY_CAPTURE_DIR}/lot3-alerte.png` })
    }
    const simultaneous = await Promise.all(Array.from({ length: 2 }, () =>
      api(adminPage, `/alerts/${oldAlert}/acknowledge`, 'PUT')))
    assert.deepEqual(simultaneous.map(response => response.status()), [204, 204])
    const nextDetail = await read(`/alerts/${oldAlert}`)
    assert.ok(nextDetail.handledAt && nextDetail.handledBy)
    const journal = await read(`/audit/business?paged=true&action=alerte_acquittee&result=Autorisé&target=${oldAlert}`)
    assert.equal(journal.total, 1)
    assert.equal((await read('/audit/integrity')).valid, true)
    const summary = await read(`/audit/summary?${dates}`)
    assert.equal(summary.events, 25)
    assert.equal(summary.success, 12)
    assert.equal(summary.failures, 13)
    assert.equal(summary.scored, 1)
    assert.ok(summary.handled >= 1)
    assert.equal(summary.activeUsers, 0)
    assert.equal(summary.recentEvents.length, 5)
    const uiAlert = '00000000-0000-0000-0000-000000000c1c'
    await adminPage.goto(`${base}/#/alerts?alert=${uiAlert}`)
    await dialog.getByText('Règle et Isolation Forest').waitFor()
    if (!(await read(`/alerts/${uiAlert}`)).handledAt) {
      await dialog.getByRole('button', { name: 'Acquitter l’alerte' }).click()
      await dialog.getByText('Alerte acquittée.', { exact: true }).waitFor()
    }
    await dialog.getByText('Acquittée', { exact: true }).waitFor()
    assert.equal((await read(`/audit/business?paged=true&action=alerte_acquittee&target=${uiAlert}`)).total, 1)
    await adminPage.goto(`${base}/#/dashboard`)
    await adminPage.getByLabel('Début inclus (UTC)').fill('2026-02-01')
    await adminPage.getByLabel('Fin exclue (UTC)').fill('2026-02-14')
    await adminPage.getByRole('button', { name: 'Appliquer les filtres' }).click()
    await adminPage.getByRole('heading', { name: 'Activité d’authentification (UTC)' }).waitFor()
    await adminPage.getByText('Modèle actif : Isolation Forest v3.').waitFor()
    if (process.env.PHS_TEST_SECURITY_CAPTURE_DIR) {
      await adminPage.screenshot({ path: `${process.env.PHS_TEST_SECURITY_CAPTURE_DIR}/lot3-dashboard.png`, fullPage: true })
    }
  }
  if (process.env.PHS_UI_REVIEW_DIR) {
    await adminPage.goto(`${base}/#/models`)
    await adminPage.getByRole('table', { name: 'Métriques et matrices de confusion' }).waitFor()
    await captureReview(adminPage, 'models')
  }
  if (process.env.PHS_TEST_SECURITY_LOT5 === '1') {
    await verifySecurity({ api, base, admin: adminPage, nonAdmins: [hospitalPage, doctorPage] })
  }
  if (process.env.PHS_TEST_AUDIT === '1') {
    const doctorId = (await (await api(doctorPage, '/auth/me')).json()).id
    const hospitalId = (await (await api(hospitalPage, '/auth/me')).json()).id
    const adminId = (await (await api(adminPage, '/auth/me')).json()).id
    const since = new Date(Date.now() - 10_000).toISOString()
    const failing = await (await browser.newContext()).newPage()
    for (const username of [doctor.username, doctor.username, doctor.username, `absent-${suffix}`]) {
      await failing.goto(base)
      await failing.locator('#username').fill(username)
      await fillSecret(failing.locator('#password'), `Faux!${randomBytes(20).toString('hex')}`)
      const attempted = failing.waitForResponse(response =>
        new URL(response.url()).pathname.endsWith('/login-actions/authenticate') && response.request().method() === 'POST')
      await failing.locator('#kc-login').click()
      assert.ok((await attempted).status() < 500)
    }
    await failing.close()
    await hospitalPage.locator('summary[aria-label^="Menu du profil"]').click()
    await hospitalPage.getByRole('link', { name: 'Déconnexion' }).click()
    await hospitalPage.getByRole('button', { name: 'Se connecter' }).waitFor()

    const audit = path => api(adminPage, `/audit/${path}`)
    assert.equal((await api(doctorPage, '/audit/authentication')).status(), 403)
    const deadline = Date.now() + 85_000
    let errors, logouts
    do {
      errors = await (await audit(`authentication?kind=LOGIN_ERROR&since=${encodeURIComponent(since)}`)).json()
      logouts = await (await audit(`authentication?kind=LOGOUT&actor=${hospitalId}`)).json()
      if (errors.filter(row => row.actor === doctorId).length >= 3 && errors.some(row => !row.actor) && logouts.length) break
      await delay(2000)
    } while (Date.now() < deadline)
    const doctorErrors = errors.filter(row => row.actor === doctorId)
    const anonymous = errors.filter(row => !row.actor)
    assert.equal(doctorErrors.length, 3)
    assert.equal(anonymous.length, 1)
    assert.ok(logouts.length > 0)
    for (const actor of [adminId, created.id, hospitalId, doctorId]) {
      const response = await audit(`authentication?kind=LOGIN&actor=${actor}`)
      assert.equal(response.status(), 200)
      const list = await response.json()
      assert.ok(list.length > 0)
      for (const row of list) {
        assert.equal(row.actor, actor)
        assert.equal(row.kind, 'LOGIN')
      }
    }
    const observed = [...doctorErrors, ...anonymous, ...logouts]
    assert.equal(new Set(observed.map(row => row.id)).size, observed.length)
    for (const row of observed) {
      assert.ok(row.id && Number.isFinite(Date.parse(row.date)) && row.ip)
      assert.equal(row.target, 'Keycloak')
      assert.deepEqual(Object.keys(row).sort(), ['action','actor','date','error','id','ip','kind','model_score','target'])
    }
    const report = await (await audit('integrity')).json()
    assert.ok(report.valid && report.entries > 0)
    const status = await (await audit('collection-status')).json()
    assert.ok(status.available && Number.isFinite(Date.parse(status.lastSuccessAt)))
    await adminPage.goto(`${base}/#/dashboard`)
    await adminPage.getByRole('status').filter({ hasText: 'Collecte Keycloak disponible' }).waitFor()
    await adminPage.getByRole('button', { name: 'Actualiser le statut de la collecte' }).click()
    await adminPage.goto(`${base}/#/auth`)
    await adminPage.getByRole('heading', { name: 'Événements Keycloak' }).waitFor()
    await adminPage.getByRole('cell', { name: 'Échec de connexion', exact: true }).first().waitFor()
    context.diagnostic(JSON.stringify({ knownErrors: doctorErrors.length, anonymousErrors: anonymous.length,
      hospitalLogouts: logouts.length, auditEntries: report.entries, rolesWithLogin: 4,
      observedIps: [...new Set(observed.map(row => row.ip))] }))
  }
  if (process.env.PHS_TEST_DETECTION_ML === '1') {
    assert.equal(base, 'http://localhost:18881')
    assert.equal(admin, 'lot1-admin')
    await adminPage.goto(`${base}/#/dashboard`)
    await adminPage.getByText('Aucun modèle actif. Les règles déterministes restent disponibles.').waitFor()
    const asAdmin = (path, method, data) => api(adminPage, path, method, data)
    const models = async () => (await asAdmin('/ml/models')).json()
    const authEvents = async path => (await asAdmin(`/audit/authentication${path}`)).json()
    assert.equal((await models()).length, 0)
    assert.ok((await authEvents('?kind=LOGIN')).every(row => row.model_score === null))
    assert.equal((await asAdmin('/ml/datasets', 'POST', { name: 'TEST-invalide.csv', content: 'x,y\n1,2' })).status(), 422)
    async function candidate(seed) {
      const csv = await (await asAdmin(`/ml/datasets/synthetic.csv?seed=${seed}`)).text()
      const imported = await asAdmin('/ml/datasets', 'POST', { name: `TEST-Lot2-${seed}.csv`, content: csv })
      assert.equal(imported.status(), 201)
      const { id } = await imported.json()
      const trained = await asAdmin(`/ml/datasets/${id}/train`, 'POST')
      assert.equal(trained.status(), 201)
      return { id, version: (await trained.json()).version }
    }
    const v1 = await candidate(42)
    assert.equal((await models()).find(m => m.version === v1.version).status, 'Entraîné')
    const decision = (version, approve) => asAdmin(`/ml/models/${version}/decision`, 'PUT', { approve })
    assert.equal((await decision(v1.version, true)).status(), 204)
    const scoreAccount = { ...assistant, username: `score-${suffix}`, email: `score-${suffix}@example.org` }
    const newAccount = await asAdmin('/users', 'POST', scoreAccount)
    assert.equal(newAccount.status(), 201)
    const scorePage = await (await browser.newContext()).newPage()
    observeToken(scorePage)
    await login(scorePage, scoreAccount.username, (await newAccount.json()).temporaryPassword, false)
    const { id: scoreActor } = await (await api(scorePage, '/auth/me')).json()
    for (const page of [hospitalPage, doctorPage, scorePage]) {
      for (const [path, method, data] of [
        ['/audit/authentication', 'GET'], ['/alerts', 'GET'], ['/ml/models', 'GET'],
        ['/ml/datasets', 'POST', { name: 'TEST.csv', content: 'x' }],
        [`/ml/datasets/${v1.id}/train`, 'POST'],
        [`/ml/models/${v1.version}/decision`, 'PUT', { approve: true }],
        [`/ml/models/${v1.version}/decision`, 'PUT', { approve: false }],
      ]) assert.equal((await api(page, path, method, data)).status(), 403)
    }
    const deadline = Date.now() + 78_000
    let scored
    do {
      scored = (await authEvents(`?kind=LOGIN&actor=${scoreActor}`)).find(row => typeof row.model_score === 'number')
      if (!scored) await delay(2000)
    } while (!scored && Date.now() < deadline)
    assert.ok(scored, 'Score réel V1 sur une connexion Keycloak collectée.')
    assert.equal((await asAdmin('/ml/datasets/00000000-0000-0000-0000-000000000001/train', 'POST')).status(), 404)
    assert.deepEqual((await models()).filter(m => m.status === 'Actif').map(m => m.version), [v1.version])
    const discarded = await candidate(44)
    const v2 = await candidate(43)
    const evaluation = (await models()).find(m => m.version === v2.version).evaluation
    assert.equal(evaluation.activeVersion, v1.version)
    assert.equal(evaluation.comparisonState, 'compared')
    assert.deepEqual(evaluation.benchmark.active.normal, evaluation.benchmark.candidate.normal)
    assert.deepEqual(evaluation.benchmark.active.anomaly, evaluation.benchmark.candidate.anomaly)
    assert.equal((await decision(discarded.version, false)).status(), 204)
    assert.equal((await decision(v2.version, true)).status(), 204)
    const all = await models()
    assert.deepEqual(all.filter(m => m.status === 'Actif').map(m => m.version), [v2.version])
    assert.equal(all.find(m => m.version === v1.version).status, 'Archivé')
    assert.equal(all.find(m => m.version === discarded.version).status, 'Rejeté')
    await adminPage.goto(`${base}/#/models`)
    await adminPage.getByRole('table', { name: 'Métriques et matrices de confusion' }).waitFor()
    await adminPage.goto(`${base}/#/dashboard`)
    await adminPage.getByText(`Modèle actif : Isolation Forest v${v2.version}.`).waitFor()
    context.diagnostic(JSON.stringify({ v1: v1.version, v2: v2.version, discarded: discarded.version,
      v1Score: scored.model_score, v2Dataset: v2.id, benchmark: evaluation.benchmark.version,
      benchmarkAccuracy: [evaluation.benchmark.active.accuracy, evaluation.benchmark.candidate.accuracy] }))
  }
  if (process.env.PHS_TEST_BUSINESS_LOT4 === '1') {
    async function makeRole(role, label) {
      const username = `${label}-${suffix}`
      const response = await api(adminPage, '/users', 'POST', {
        username, email: `${username}@example.org`, firstName: label, lastName: 'Recette', role,
      })
      assert.equal(response.status(), 201)
      const page = await (await browser.newContext()).newPage()
      observeToken(page)
      await login(page, username, (await response.json()).temporaryPassword, false)
      return page
    }
    await verifyBusiness({ api, base, admin: adminPage, hospital: hospitalPage,
      assistant: await makeRole('ASSISTANT', 'assistant-a'), otherAssistant: await makeRole('ASSISTANT', 'assistant-b'),
      doctors: [doctorPage, await makeRole('MEDECIN', 'medecin-b'), await makeRole('MEDECIN', 'medecin-c')], suffix })
  }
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
    if (process.env.PHS_TEST_ML_COMPARISON === '1') {
      const other = await api(adminPage, '/ml/datasets/synthetic.csv?seed=43')
      const importedOther = await api(adminPage, '/ml/datasets', 'POST', { name: 'candidat.csv', content: await other.text() })
      assert.equal(importedOther.status(), 201)
      const otherId = (await importedOther.json()).id
      async function trainCandidate() {
        const response = await api(adminPage, `/ml/datasets/${otherId}/train`, 'POST')
        assert.equal(response.status(), 201)
        return (await response.json()).version
      }
      const rejected = await trainCandidate()
      const stale = await trainCandidate()
      const approved = await trainCandidate()
      const candidates = await (await api(adminPage, '/ml/models')).json()
      const evaluation = candidates.find(item => item.version === approved).evaluation
      assert.equal(evaluation.activeVersion, version)
      assert.match(evaluation.benchmark.sha256, /^[a-f0-9]{64}$/)
      assert.equal(evaluation.benchmark.active.normal, evaluation.benchmark.candidate.normal)
      assert.equal(evaluation.benchmark.active.anomaly, evaluation.benchmark.candidate.anomaly)
      await adminPage.goto(`${base}/#/models`)
      await adminPage.getByRole('heading', { name: `Évaluation de la version ${approved}` }).waitFor()
      await adminPage.getByRole('table', { name: 'Métriques et matrices de confusion' }).waitFor()
      await noOverflow(adminPage)
      assert.equal((await api(adminPage, `/ml/models/${rejected}/decision`, 'PUT', { approve: false })).status(), 204)
      assert.equal((await api(adminPage, `/ml/models/${approved}/decision`, 'PUT', { approve: true })).status(), 204)
      assert.equal((await api(adminPage, `/ml/models/${stale}/decision`, 'PUT', { approve: true })).status(), 409)
      const statuses = await (await api(adminPage, '/ml/models')).json()
      assert.deepEqual(statuses.filter(item => item.status === 'Actif').map(item => item.version), [approved])
      assert.equal(statuses.find(item => item.version === version).status, 'Archivé')
      assert.equal(statuses.find(item => item.version === rejected).status, 'Rejeté')
      assert.equal((await api(doctorPage, '/alerts')).status(), 403)
      const alerts = await (await api(adminPage, '/alerts')).json()
      const alert = alerts.find(item => !item.handledAt)
      assert.ok(alert, 'La pile isolée doit contenir une alerte de test.')
      assert.equal((await api(doctorPage, `/alerts/${alert.id}/acknowledge`, 'PUT')).status(), 403)
      assert.equal((await api(adminPage, `/alerts/${alert.id}/acknowledge`, 'PUT')).status(), 204)
      assert.ok((await (await api(adminPage, `/alerts/${alert.id}`)).json()).handledAt)
      assert.equal((await (await api(adminPage, '/audit/integrity')).json()).valid, true)
    }

  }



  const activeDoctor = await (await api(doctorPage, '/auth/me')).json()
  const changed = await api(adminPage, `/users/${activeDoctor.id}`, 'PUT', { ...doctor, role: 'ASSISTANT' })
  assert.equal(changed.status(), 200)
  assert.equal((await api(doctorPage, '/auth/me')).status(), 401)
  await doctorPage.bringToFront()
  await doctorPage.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
  await doctorPage.getByRole('button', { name: 'Se connecter' }).waitFor()

  await adminPage.locator('summary[aria-label^="Menu du profil"]').click()
  await adminPage.getByRole('link', { name: 'Déconnexion' }).click()
  await adminPage.getByRole('button', { name: 'Se connecter' }).waitFor()
  await adminSibling.getByRole('button', { name: 'Se connecter' }).waitFor()
  assert.equal((await api(adminPage, '/auth/me')).status(), 401)
})

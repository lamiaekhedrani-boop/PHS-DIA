import assert from 'node:assert/strict'
import { mkdtemp, readdir, readFile, rm } from 'node:fs/promises'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import test from 'node:test'
import { setTimeout as delay } from 'node:timers/promises'
import { chromium } from 'playwright'
import { build, createServer, preview } from 'vite'

async function waitFor(check, expected) {
  for (let attempt = 0; attempt < 100; attempt++) {
    const result = await check()
    if (result) return result
    await delay(50)
  }
  assert.fail(`État attendu dans le navigateur : ${expected}.`)
}

function luminance(color) {
  const channels = color.match(/\d+/g).slice(0, 3).map((value) => {
    const channel = Number(value) / 255
    return channel <= 0.04045 ? channel / 12.92 : ((channel + 0.055) / 1.055) ** 2.4
  })
  return channels[0] * 0.2126 + channels[1] * 0.7152 + channels[2] * 0.0722
}

test('Chromium vérifie les thèmes, le focus et les parcours métier', {
  timeout: 60000,
}, async (context) => {
  const temporaryDirectory = await mkdtemp(join(tmpdir(), 'phs-dia-browser-'))
  const output = { outDir: join(temporaryDirectory, 'dist') }
  let vite
  let dev
  let browser
  context.after(async () => {
    await browser?.close()
    await vite?.close()
    await dev?.close()
    await rm(temporaryDirectory, { recursive: true, force: true })
  })

  const originalNodeEnv = process.env.NODE_ENV
  await build({ build: output, logLevel: 'error' })
  vite = await preview({ build: output, preview: { host: '127.0.0.1', port: 0 } })
  const url = vite.resolvedUrls.local[0]
  browser = await chromium.launch({ channel: 'chromium' })
  let page

  const evaluate = (expression) => page.evaluate(expression)
  const key = (name) => page.keyboard.press(name)
  const media = (colorScheme) => page.emulateMedia({ colorScheme, reducedMotion: 'reduce' })
  const background = () => evaluate('getComputedStyle(document.documentElement).backgroundColor')
  const activeLabel = () => evaluate('document.activeElement.getAttribute("aria-label") ?? document.activeElement.textContent.trim()')
  const screenshot = async (name) => {
    if (!process.env.PHS_DIA_CAPTURE_DIR) return
    await page.screenshot({ path: join(process.env.PHS_DIA_CAPTURE_DIR, name) })
  }

  async function assertNoHorizontalOverflow(label) {
    const layout = await evaluate(`(() => {
      const { clientWidth, scrollWidth } = document.documentElement
      const overflowing = [...document.querySelectorAll('body *')]
        .filter(element => element.getBoundingClientRect().right > clientWidth)
        .slice(0, 10)
        .map(element => element.tagName + '.' + element.getAttribute('class'))
      return { clientWidth, scrollWidth, overflowing }
    })()`)
    assert.ok(layout.scrollWidth <= layout.clientWidth, label + ' ' + JSON.stringify(layout))
  }
  async function browserCase(name, captureId, run) {
    await context.test(name, async subtest => {
      const browserContext = await browser.newContext()
      subtest.after(() => browserContext.close())
      page = await browserContext.newPage()
      page.setDefaultTimeout(5000)
      const errors = []
      page.on('pageerror', error => errors.push(error.message))
      page.on('console', message => {
        if (!['error', 'warning'].includes(message.type())) return
        const { url: source } = message.location()
        // Chromium demande cette icône par défaut, même sans lien dans le document.
        if ([url, devUrl].some(address => source === new URL('/favicon.ico', address).href) &&
          message.text().includes('404 (Not Found)')) return
        errors.push(source ? `${source} ${message.text()}` : message.text())
      })
      try {
        await run()
        assert.deepEqual(errors, [])
      } catch (error) {
        try {
          const state = await evaluate(`(() => {
            const active = document.activeElement
            return {
              route: location.pathname + location.hash,
              title: document.querySelector('h1')?.textContent,
              focus: active?.tagName,
              focusId: active?.id,
              focusLabel: active?.getAttribute('aria-label'),
              dialogOpen: Boolean(document.querySelector('dialog[open]')),
              viewport: [innerWidth, innerHeight],
              theme: document.documentElement.dataset.theme,
            }
          })()`)
          subtest.diagnostic(JSON.stringify(state))
          // Les deux serveurs du test ne desservent que le build ou les données synthétiques.
          const origin = await evaluate('location.origin')
          if ([url, devUrl].some(address => new URL(address).origin === origin)) {
            await screenshot(`echec-chromium-${captureId}.png`)
          }
        } catch (diagnosticError) {
          subtest.diagnostic(`Diagnostic Chromium indisponible. ${diagnosticError.message}`)
        }
        throw error
      }
    })
  }

  const select = (value) => page.locator('select').selectOption(value)

  if (originalNodeEnv === undefined) delete process.env.NODE_ENV
  else process.env.NODE_ENV = originalNodeEnv
  dev = await createServer({ logLevel: 'error', server: { host: '127.0.0.1', port: 0 } })
  await dev.listen()
  const devUrl = dev.resolvedUrls.local[0]
  await browserCase('Chromium vérifie la galerie de développement, les thèmes et le clavier', 'galerie', async () => {
    await media('light')
    await page.goto(`${devUrl}#/composants`)
    await waitFor(() => evaluate('location.hash === "#/composants" && Boolean(document.getElementById("bootstrap-title"))'), 'la galerie de développement rendue par React')
    assert.equal(await background(), 'rgb(248, 250, 255)')
    await media('dark')
    assert.equal(await background(), 'rgb(17, 24, 39)')
    await select('light')
    assert.equal(await background(), 'rgb(248, 250, 255)')
    await media('light')
    await select('dark')
    assert.equal(await background(), 'rgb(17, 24, 39)')
    await evaluate('document.querySelector("select").dataset.beforeReload = "true"')
    await page.reload()
    await waitFor(() => evaluate(`(() => {
      const selector = document.querySelector('select')
      return selector?.value === 'dark' && !selector.dataset.beforeReload &&
        getComputedStyle(document.documentElement).backgroundColor === 'rgb(17, 24, 39)'
    })()`), 'le thème sombre restauré après rechargement')
    assert.equal(await background(), 'rgb(17, 24, 39)')
    await select('system')
    assert.equal(await background(), 'rgb(248, 250, 255)')

    for (const width of [320, 768, 1280]) {
      await page.setViewportSize({ width, height: 900 })
      for (const scheme of ['light', 'dark']) {
        await media(scheme)
        await assertNoHorizontalOverflow(`${width}px / ${scheme}`)
      }
      assert.equal(await evaluate('getComputedStyle(document.querySelector("aside")).display !== "none"'), width === 1280)
    }
    for (const scheme of ['light', 'dark']) {
      await media(scheme)
      const pairs = await evaluate(`(() => {
        const style = (selector) => getComputedStyle(document.querySelector(selector))
        return [
          ['Texte principal', style('html').color, style('html').backgroundColor, 4.5],
          ['Bouton', style('[aria-pressed]').color, style('[aria-pressed]').backgroundColor, 4.5],
          ['Saisie', style('input').color, style('input').backgroundColor, 4.5],
          ['Bordure de saisie', style('input').borderColor, style('input').backgroundColor, 3],
          ['Thème', style('select').color, style('select').backgroundColor, 4.5],
          ['Statut', style('#apercu div span').color, style('#apercu div span').backgroundColor, 4.5],
        ]
      })()`)
      for (const [name, foreground, backgroundColor, threshold] of pairs) {
        const colors = [foreground, backgroundColor].map(luminance).sort((first, second) => second - first)
        const ratio = (colors[0] + 0.05) / (colors[1] + 0.05)
        assert.ok(ratio >= threshold, `${name} / ${scheme} : ${ratio.toFixed(2)} < ${threshold}`)
      }
    }
    for (const scheme of ['light', 'dark']) {
      await media(scheme)
      await screenshot(`phs-dia-desktop-${scheme}.png`)
    }

    await page.setViewportSize({ width: 320, height: 900 })
    for (const scheme of ['light', 'dark']) {
      await media(scheme)
      await screenshot(`phs-dia-mobile-${scheme}.png`)
    }
    await key('Tab')
    assert.equal(await activeLabel(), 'Aller au contenu principal')
    await key('Enter')
    await waitFor(() => evaluate('document.activeElement.id === "contenu"'), 'le focus sur le contenu principal')
    await evaluate('document.querySelector("[aria-haspopup=dialog]").focus()')
    assert.equal(await activeLabel(), 'Ouvrir le menu')
    await key('Enter')
    await waitFor(() => evaluate('document.querySelector("dialog").open'), 'le menu mobile ouvert')
    assert.equal(await activeLabel(), 'Fermer le menu')
    await key('Shift+Tab')
    assert.equal(await activeLabel(), '◫Composants')
    await key('Tab')
    assert.equal(await activeLabel(), 'Fermer le menu')
    await key('Escape')
    await waitFor(() => evaluate('document.querySelector("[aria-haspopup=dialog]").getAttribute("aria-expanded") === "false"'),
      'le menu mobile fermé après Échap')
    assert.equal(await activeLabel(), 'Ouvrir le menu')

    await key('Enter')
    await key('Tab')
    await key('Tab')
    await key('Enter')
    await waitFor(() => evaluate('document.querySelector("[aria-haspopup=dialog]").getAttribute("aria-expanded") === "false" && document.activeElement.id === "composants"'),
      'le menu fermé et le focus sur la section des composants')
    // Le focus de la section est vérifié ci-dessus. Ancrer le parcours séquentiel
    // sur un contrôle natif permet de vérifier la tabulation entre les composants.
    const input = page.locator('#composants input')
    await input.focus()
    assert.equal(await evaluate('document.activeElement === document.querySelector("#composants input")'), true)
    await key('Tab')
    await waitFor(async () => await activeLabel() === 'Aperçu du chargement', 'le focus clavier sur le bouton de chargement')
    await key('Space')
    await waitFor(() => evaluate('Boolean(document.querySelector("[role=status]"))'), 'le statut de chargement annoncé')
    assert.equal(await evaluate('document.activeElement.getAttribute("aria-pressed")'), 'true')
    assert.match(await evaluate('document.querySelector("[role=status]").textContent'), /Chargement de démonstration/)
    assert.equal(await evaluate('getComputedStyle(document.querySelector("[role=status] span")).animationName'), 'none')
  })

  await browserCase('Le build de production bloque les routes métier et exclut la démonstration', 'production', async () => {
    await page.goto(url)
    await waitFor(() => evaluate("document.querySelector('h1')?.textContent === 'Accès protégé'"), 'le refus à la racine')
    await page.goto(`${url}#/records?patient=PAT-2`)
    await waitFor(() => evaluate(`location.href === ${JSON.stringify(url + '#/records?patient=PAT-2')} && document.querySelector('h1')?.textContent === 'Accès protégé'`), 'la page protégée à son URL directe')
    assert.equal(await evaluate('document.querySelectorAll("select").length'), 0)
    const assetsPath = join(output.outDir, 'assets')
    const assets = await readdir(assetsPath)
    const scripts = await Promise.all(assets.filter(name => name.endsWith('.js')).map(name => readFile(join(assetsPath, name), 'utf8')))
    assert.doesNotMatch(scripts.join(' '), /Rôle de démo|Synthétique 01|Tableau de bord médical|demo-4-1|Interface initialisée|Aperçu du chargement/)
  })

  await browserCase('Chromium conserve l’en-tête et le menu profil dans la fenêtre avec une police Linux large', 'entete', async () => {
    await page.goto(devUrl)
    await page.getByRole('heading', { name: 'Supervision de la sécurité', exact: true }).waitFor()
    // Les métriques de DejaVu Sans reproduisent le dépassement observé sous Ubuntu CI.
    await page.addStyleTag({ content: ':root { --font: "DejaVu Sans", system-ui, sans-serif; }' })
    for (const width of [320, 768, 1440]) {
      await page.setViewportSize({ width, height: 900 })
      for (const scheme of ['light', 'dark']) {
        await media(scheme)
        for (const role of ['ADMIN_SYS', 'ADMIN_HOSP', 'ASSISTANT', 'MEDECIN']) {
          await evaluate('location.hash = "/settings"')
          await page.getByRole('heading', { name: 'Paramètres', exact: true }).waitFor()
          await page.locator('select[name="demo-role"]').selectOption(role)
          await waitFor(() => evaluate('location.hash === "#/dashboard"'), 'le dashboard après le changement de rôle')
          const label = `${role} / ${width}px / ${scheme} / DejaVu Sans`
          await assertNoHorizontalOverflow(label)
          const bounds = await page.getByRole('banner').evaluate(header => {
            const groups = [...header.children].map(element => element.getBoundingClientRect())
            const box = header.getBoundingClientRect()
            const style = header.ownerDocument.defaultView.getComputedStyle(header)
            return {
              left: groups[0].left,
              right: groups[1].right,
              contentLeft: box.left + parseFloat(style.paddingLeft),
              contentRight: box.right - parseFloat(style.paddingRight),
              separation: groups[1].left - groups[0].right,
            }
          })
          assert.ok(bounds.left >= bounds.contentLeft - 0.02 && bounds.right <= bounds.contentRight + 0.02
            && bounds.separation >= 0, label + ' ' + JSON.stringify(bounds))
          const profile = page.locator('header details')
          const summary = profile.locator('summary')
          await summary.focus()
          await summary.press('Enter')
          assert.equal(await profile.evaluate(element => element.open), true)
          await profile.getByRole('link', { name: 'Mon profil', exact: true }).waitFor()
          await assertNoHorizontalOverflow(label + ' / menu ouvert')
          await summary.press('Escape')
          assert.equal(await profile.evaluate(element => element.open), false)
          assert.equal(await summary.evaluate(element => element === element.ownerDocument.activeElement), true)
        }
      }
    }
  })

  await browserCase('Chromium parcourt les quatre espaces métier et vérifie leurs restrictions', 'metier', async () => {
    const navigate = hash => evaluate(`location.hash = ${JSON.stringify(hash)}`)
    const title = text => waitFor(() => evaluate(`document.querySelector('h1')?.textContent === ${JSON.stringify(text)}`), text)
    const click = (text, scope = 'main') => page.locator(scope).getByRole('button', { name: text, exact: true }).click()
    const bodyHas = text => evaluate(`document.querySelector('main').textContent.includes(${JSON.stringify(text)})`)
    const expectText = text => waitFor(() => bodyHas(text), text)
    const fill = async (selector, value) => {
      const field = page.locator(selector)
      if (await field.evaluate(element => element.tagName) === 'SELECT') await field.selectOption(value)
      else await field.fill(value)
    }
    const link = href => page.locator('a[href="' + href + '"]:visible').click()
    const role = async value => {
      await navigate('/settings')
      await title('Paramètres')
      await fill('main select[name=demo-role]', value)
    }
    const captureDashboard = async name => {
      for (const scheme of ['light', 'dark']) {
        await media(scheme)
        await screenshot(`refonte-${name}-${scheme}.png`)
      }
      await media('light')
    }

    await media('light')
    await page.setViewportSize({ width: 1440, height: 1024 })
    await page.goto(devUrl)
    await title('Supervision de la sécurité').catch(async error => {
      assert.fail(`${error.message} ${await evaluate('location.href + " " + document.body.innerText')}`)
    })
    await captureDashboard('admin-system')
    assert.equal(await evaluate('document.querySelector("aside nav a[aria-current=page]").textContent.trim()'), 'Tableau de bord')
    await page.setViewportSize({ width: 768, height: 900 })
    await evaluate('window.scrollTo(0, document.body.scrollHeight)')
    assert.equal(await evaluate('Math.round(document.querySelector("#root > div > header").getBoundingClientRect().top)'), 0)
    assert.equal(await evaluate('document.querySelector("dialog").open'), false)
    assert.equal(await evaluate('document.querySelector("header select")'), null)
    await evaluate('document.querySelector("[aria-haspopup=dialog]").focus()')
    await key('Enter')
    await waitFor(() => evaluate('document.querySelector("dialog").open'), 'tiroir ouvert')
    await key('Escape')
    await waitFor(() => evaluate('!document.querySelector("dialog").open'), 'tiroir fermé par Échap')
    assert.equal(await activeLabel(), 'Ouvrir la navigation')
    await evaluate('document.querySelector("header button[aria-label^=PHS-DIA]").click()')
    await waitFor(() => evaluate('document.querySelector("dialog").open'), 'tiroir ouvert par le logo')
    await page.mouse.click(600, 200)
    await waitFor(() => evaluate('!document.querySelector("dialog").open'), 'tiroir fermé par le fond')
    await evaluate('document.querySelector("header details summary").click()')
    await link('#/profile')
    await title('Mon profil')
    await expectText('demo-1-1@example.invalid')
    await evaluate('document.querySelector("header details summary").click()')
    await link('#/settings')
    await title('Paramètres')
    await fill('main select:not([name])', 'dark')
    assert.equal(await background(), 'rgb(17, 24, 39)')
    await fill('main select:not([name])', 'system')
    await evaluate('document.querySelector("[aria-haspopup=dialog]").click()')
    await link('#/users')
    await title('Comptes utilisateurs')
    assert.equal(await evaluate('document.querySelector("dialog").open'), false)
    assert.equal(await evaluate('document.activeElement.id'), 'contenu')
    assert.equal(await evaluate('window.scrollY'), 0)
    await click('Créer un compte')
    for (const [name, value] of Object.entries({ username: 'profil-test', email: 'profil-test@example.invalid', firstName: 'Profil', lastName: 'Test' })) {
      await fill(`dialog input[name=${name}]`, value)
    }
    await click('Enregistrer le compte', 'dialog[open]')
    await expectText('Compte enregistré.')
    await fill('input[type=search]', 'profil-test')
    await expectText('profil-test')
    assert.equal(await evaluate('document.querySelectorAll("tbody tr").length'), 1)
    await click('Réinitialiser')
    await navigate('/auth')
    await title('Événements Keycloak')
    await navigate('/audit')
    await title('Traçabilité métier')
    await navigate('/models')
    await title('Modèles de détection')
    await evaluate(`(() => {
      const transfer = new DataTransfer()
      transfer.items.add(new File(['connexions,is_anomaly\\n1,0\\n40,1'], 'demo.csv'))
      const input = document.querySelector('input[type=file]')
      input.files = transfer.files
      input.dispatchEvent(new Event('change', { bubbles: true }))
    })()`)
    await click('Importer')
    await expectText('Dataset synthétique importé.')
    await click('Réentraîner')
    await expectText('Réentraînement simulé terminé.')
    await click('Valider')
    await click('Confirmer la décision', 'dialog[open]')
    await expectText('Décision enregistrée.')
    await navigate('/dashboard')
    await title('Supervision de la sécurité')
    await link('#/alerts?alert=ALT-1')
    await title('Alertes de sécurité')
    await waitFor(() => evaluate('Boolean(document.querySelector("dialog[open]"))'), 'détail de l’alerte ouvert')
    await click('Acquitter l’alerte', 'dialog[open]')
    await expectText('Alerte acquittée.')

    await role('ADMIN_HOSP')
    await title('Tableau de bord hospitalier')
    await captureDashboard('admin-hospital')
    assert.equal(await evaluate('document.querySelectorAll("table").length'), 0)
    await navigate('/patients')
    await title('Dossiers administratifs')
    await click('Suivant')
    await expectText('Page 2 sur 3')
    await navigate('/records?patient=PAT-2')
    await title('Page indisponible pour ce rôle')
    await navigate('/dashboard')
    await title('Tableau de bord hospitalier')
    await link('#/patients?create=1')
    await title('Dossiers administratifs')
    await waitFor(() => evaluate('Boolean(document.querySelector("dialog[open]"))'), 'création depuis le dashboard')
    await fill('dialog input[name=firstName]', 'Patient')
    await fill('dialog input[name=lastName]', 'Intégration')
    await fill('dialog input[name=birthDate]', '1990-01-01')
    await fill('dialog select[name=sex]', 'Non renseigné')
    await click('Enregistrer le dossier', 'dialog[open]')
    await expectText('Dossier enregistré.')
    await fill('input[type=search]', 'integration')
    await expectText('Patient Intégration')
    assert.equal(await evaluate('document.querySelectorAll("tbody tr").length'), 1)
    await navigate('/assignments?patient=PAT-20')
    await title('Affectations')
    await fill('select[name=target]', 'demo-4-1')
    await click('Affecter')
    await expectText('Affectation enregistrée.')

    await role('ASSISTANT')
    await title('Mon tableau de bord administratif')
    await captureDashboard('assistant')
    assert.equal(await bodyHas('Patient Intégration'), false)
    await navigate('/assignments?patient=PAT-20')
    await expectText('Dossier indisponible pour ce rôle.')
    await navigate('/audit')
    await title('Page indisponible pour ce rôle')

    await role('MEDECIN')
    await title('Tableau de bord médical')
    await captureDashboard('doctor')
    assert.equal(await bodyHas('Créer un dossier'), false)
    assert.equal(await evaluate(`document.querySelectorAll('main table[aria-label="Patients affectés"]').length`), 0)
    await navigate('/clinical-patients')
    await title('Mes patients affectés')
    assert.equal(await evaluate('document.querySelector("tbody tr td button")?.textContent'), 'PAT-20')
    await navigate('/records?patient=PAT-2')
    await title('Dossier médical · Patient Synthétique 02')
    assert.equal(await evaluate('[...document.querySelectorAll("ol[aria-label] button")].length'), 1)
    await click('Ajouter une entrée')
    await fill('dialog select[name=kind]', 'Prescription')
    await fill('dialog textarea', 'Prescription fictive pour le test Chrome.')
    await click('Enregistrer l’entrée', 'dialog[open]')
    await expectText('Prescription fictive pour le test Chrome.')
    await navigate('/records?patient=PAT-1')
    await title('Dossier médical indisponible')
    await navigate('/dashboard')
    await title('Tableau de bord médical')

    await evaluate('document.documentElement.dataset.beforeReload = "true"')
    await page.reload()
    await waitFor(() => evaluate('!document.documentElement.dataset.beforeReload && document.querySelector("h1")?.textContent === "Tableau de bord médical"'),
      'le dashboard du médecin restauré dans le nouveau document')

    for (const width of [320, 768, 1440, 1920]) {
      await page.setViewportSize({ width, height: 900 })
      for (const scheme of ['light', 'dark']) {
        await media(scheme)
        for (const [value, heading] of [
          ['ADMIN_SYS', 'Supervision de la sécurité'],
          ['ADMIN_HOSP', 'Tableau de bord hospitalier'],
          ['ASSISTANT', 'Mon tableau de bord administratif'],
          ['MEDECIN', 'Tableau de bord médical'],
        ]) {
          await role(value)
          await title(heading)
          assert.equal(await evaluate('document.querySelector("dialog").open'), false)
          await assertNoHorizontalOverflow(`${value} / ${width}px / ${scheme}`)
          const pages = {
            ADMIN_SYS: [['users', 'Comptes utilisateurs'], ['auth', 'Événements Keycloak'], ['audit', 'Traçabilité métier'], ['alerts', 'Alertes de sécurité'], ['models', 'Modèles de détection']],
            ADMIN_HOSP: [['patients', 'Dossiers administratifs'], ['assignments', 'Affectations']],
            ASSISTANT: [['patients', 'Mes dossiers administratifs'], ['assignments', 'Affectations']],
            MEDECIN: [['clinical-patients', 'Mes patients affectés'], ['records?patient=PAT-2', 'Dossier médical · Patient Synthétique 02']],
          }
          for (const [path, pageTitle] of pages[value]) {
            await navigate('/' + path)
            await title(pageTitle)
            await assertNoHorizontalOverflow(`${path} / ${width}px / ${scheme}`)
            if (width === 1440) await screenshot(`verification-${value.toLowerCase()}-${path.split('?')[0]}-${scheme}.png`)
          }
        }
      }
    }
  })
})

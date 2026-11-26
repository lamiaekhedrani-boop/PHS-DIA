import assert from 'node:assert/strict'
import { spawn } from 'node:child_process'
import { mkdtemp, rm, writeFile } from 'node:fs/promises'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import test from 'node:test'
import { setTimeout as delay } from 'node:timers/promises'
import { build, preview } from 'vite'

async function waitFor(check, expected) {
  for (let attempt = 0; attempt < 100; attempt++) {
    const result = await check()
    if (result) return result
    await delay(50)
  }
  assert.fail(`État attendu dans le navigateur : ${expected}.`)
}

async function waitForDevTools(chrome) {
  let stderr = ''
  let timer
  try {
    return await new Promise((resolve, reject) => {
      const fail = (reason) => reject(new Error(
        `Chrome n’a pas annoncé son adresse DevTools (${reason}).\n${stderr.trim() || 'Aucune sortie stderr.'}`,
      ))
      timer = setTimeout(() => fail('15 s écoulées'), 15_000)
      chrome.stderr.setEncoding('utf8')
      chrome.stderr.on('data', (chunk) => {
        stderr = (stderr + chunk).slice(-8192)
        const address = stderr.match(/DevTools listening on (ws:\/\/(?:127\.0\.0\.1|\[::1\]):\d+)\/devtools\/browser\/[^\s]+\r?\n/)
        if (address) resolve(address[1].replace('ws:', 'http:'))
      })
      chrome.once('error', (error) => fail(error.message))
      chrome.once('close', (code, signal) => fail(signal ? `signal ${signal}` : `code de sortie ${code}`))
    })
  } finally {
    clearTimeout(timer)
  }
}

async function connect(socketUrl, errors) {
  const socket = new WebSocket(socketUrl)
  await new Promise((resolve, reject) => {
    socket.addEventListener('open', resolve, { once: true })
    socket.addEventListener('error', reject, { once: true })
  })
  const pending = new Map()
  let nextId = 0
  socket.addEventListener('message', ({ data }) => {
    const message = JSON.parse(data)
    if (message.method === 'Runtime.exceptionThrown') errors.push(message.params.exceptionDetails.text)
    if (message.method === 'Runtime.consoleAPICalled' && ['error', 'warning'].includes(message.params.type)) {
      errors.push(message.params.args.map((argument) => argument.value ?? argument.description).join(' '))
    }
    pending.get(message.id)?.(message)
    pending.delete(message.id)
  })

  return {
    close: () => socket.close(),
    send(method, params = {}) {
      const id = ++nextId
      return new Promise((resolve, reject) => {
        pending.set(id, (message) => {
          if (message.error) reject(new Error(message.error.message))
          else resolve(message.result)
        })
        socket.send(JSON.stringify({ id, method, params }))
      })
    },
  }
}

function luminance(color) {
  const channels = color.match(/\d+/g).slice(0, 3).map((value) => {
    const channel = Number(value) / 255
    return channel <= 0.04045 ? channel / 12.92 : ((channel + 0.055) / 1.055) ** 2.4
  })
  return channels[0] * 0.2126 + channels[1] * 0.7152 + channels[2] * 0.0722
}

test('Chrome vérifie les thèmes, le focus et les trois largeurs de référence', {
  skip: !process.env.PHS_DIA_CHROME,
  timeout: 30000,
}, async (context) => {
  const temporaryDirectory = await mkdtemp(join(tmpdir(), 'phs-dia-browser-'))
  const output = { outDir: join(temporaryDirectory, 'dist') }
  const profile = join(temporaryDirectory, 'chrome')
  let vite
  let chrome
  let chromeExit
  context.after(async () => {
    chrome?.kill()
    await chromeExit
    await vite?.close()
    await rm(temporaryDirectory, { recursive: true, force: true })
  })

  await build({ build: output, logLevel: 'error' })
  vite = await preview({ build: output, preview: { host: '127.0.0.1', port: 0 } })
  const url = vite.resolvedUrls.local[0]
  chrome = spawn(process.env.PHS_DIA_CHROME, [
    '--headless', '--disable-dev-shm-usage', '--no-first-run', '--no-default-browser-check',
    '--remote-debugging-port=0', `--user-data-dir=${profile}`, 'about:blank',
  ], { stdio: ['ignore', 'ignore', 'pipe'] })
  chromeExit = new Promise((resolve) => chrome.once('close', resolve))
  const devToolsUrl = await waitForDevTools(chrome)
  const page = await waitFor(async () => {
    const response = await fetch(`${devToolsUrl}/json/list`, { signal: context.signal })
    assert.ok(response.ok, `DevTools a répondu HTTP ${response.status} à /json/list.`)
    const targets = await response.json()
    return targets.find((target) => target.type === 'page' && target.webSocketDebuggerUrl)
  }, 'une page avec une adresse WebSocket dans la liste des cibles DevTools')
  const errors = []
  const { send, close } = await connect(page.webSocketDebuggerUrl, errors)
  context.after(close)
  await send('Runtime.enable')
  await send('Page.enable')

  async function evaluate(expression) {
    const response = await send('Runtime.evaluate', { expression, returnByValue: true })
    assert.equal(response.exceptionDetails, undefined, response.exceptionDetails?.exception?.description)
    return response.result.value
  }

  async function key(name, modifiers = 0) {
    const virtualKey = { Tab: 9, Enter: 13, Escape: 27, ' ': 32 }[name]
    for (const type of ['keyDown', 'keyUp']) {
      await send('Input.dispatchKeyEvent', {
        type,
        key: name,
        code: name === ' ' ? 'Space' : name,
        windowsVirtualKeyCode: virtualKey,
        modifiers,
        ...(type === 'keyDown' && name === 'Enter' ? { text: '\r' } : {}),
        ...(type === 'keyDown' && name === ' ' ? { text: ' ' } : {}),
      })
    }
  }

  const media = (scheme) => send('Emulation.setEmulatedMedia', {
    features: [{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: 'reduce' }],
  })
  const background = () => evaluate('getComputedStyle(document.documentElement).backgroundColor')
  const activeLabel = () => evaluate('document.activeElement.getAttribute("aria-label") ?? document.activeElement.textContent.trim()')
  const screenshot = async (name) => {
    if (!process.env.PHS_DIA_CAPTURE_DIR) return
    const { data } = await send('Page.captureScreenshot', { format: 'png' })
    await writeFile(join(process.env.PHS_DIA_CAPTURE_DIR, name), Buffer.from(data, 'base64'))
  }
  const select = (value) => evaluate(`(() => {
    const selector = document.querySelector('select')
    selector.value = '${value}'
    selector.dispatchEvent(new Event('change', { bubbles: true }))
  })()`)

  await media('light')
  await send('Page.navigate', { url })
  await waitFor(() => evaluate('Boolean(document.querySelector("h1"))'), 'le titre principal après la navigation')
  assert.equal(await background(), 'rgb(248, 250, 255)')
  await media('dark')
  assert.equal(await background(), 'rgb(17, 24, 39)')
  await select('light')
  assert.equal(await background(), 'rgb(248, 250, 255)')
  await media('light')
  await select('dark')
  assert.equal(await background(), 'rgb(17, 24, 39)')
  await evaluate('document.querySelector("select").dataset.beforeReload = "true"')
  await send('Page.reload')
  await waitFor(() => evaluate(`(() => {
    const selector = document.querySelector('select')
    return selector?.value === 'dark' && !selector.dataset.beforeReload &&
      getComputedStyle(document.documentElement).backgroundColor === 'rgb(17, 24, 39)'
  })()`), 'le thème sombre restauré après rechargement')
  assert.equal(await background(), 'rgb(17, 24, 39)')
  await select('system')
  assert.equal(await background(), 'rgb(248, 250, 255)')

  for (const width of [320, 768, 1280]) {
    await send('Emulation.setDeviceMetricsOverride', { width, height: 900, deviceScaleFactor: 1, mobile: false })
    for (const scheme of ['light', 'dark']) {
      await media(scheme)
      assert.equal(await evaluate('document.documentElement.scrollWidth <= innerWidth'), true, `${width}px / ${scheme}`)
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

  await send('Emulation.setDeviceMetricsOverride', { width: 320, height: 900, deviceScaleFactor: 1, mobile: false })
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
  await key('Tab', 8)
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
  await waitFor(() => evaluate('!document.querySelector("dialog").open && document.activeElement.id === "composants"'),
    'le menu fermé et le focus sur la section des composants')
  await key('Tab')
  await key('Tab')
  assert.equal(await activeLabel(), 'Aperçu du chargement')
  await key(' ')
  await waitFor(() => evaluate('Boolean(document.querySelector("[role=status]"))'), 'le statut de chargement annoncé')
  assert.equal(await evaluate('getComputedStyle(document.querySelector("[role=status] span")).animationName'), 'none')
  assert.deepEqual(errors, [])
})

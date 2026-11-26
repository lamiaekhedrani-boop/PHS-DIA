import assert from 'node:assert/strict'
import test from 'node:test'
import { createElement } from 'react'
import { renderToStaticMarkup } from 'react-dom/server'
import { createServer } from 'vite'

test('Le rendu sans la démonstration affiche l’accès protégé en français', async (context) => {
  const vite = await createServer({ server: { middlewareMode: true, ws: false } })
  context.after(() => vite.close())

  const { App } = await vite.ssrLoadModule('/src/app/App.tsx')
  const html = renderToStaticMarkup(createElement(App))

  assert.match(html, /<main\b/)
  assert.match(html, /<h1>Accès protégé<\/h1>/)
  assert.doesNotMatch(html, /Rôle de démo|Interface initialisée/)
})

test('Les composants essentiels exposent leurs éléments natifs et leurs libellés', async (context) => {
  const vite = await createServer({ server: { middlewareMode: true, ws: false } })
  context.after(() => vite.close())

  const { AppShell } = await vite.ssrLoadModule('/src/components/layout/AppShell.tsx')
  const { ThemeSelector } = await vite.ssrLoadModule('/src/components/ui/ThemeSelector.tsx')
  const { BootstrapPage } = await vite.ssrLoadModule('/src/pages/bootstrap/BootstrapPage.tsx')
  const { LoadingState } = await vite.ssrLoadModule('/src/components/ui/LoadingState.tsx')
  const html = renderToStaticMarkup(createElement(AppShell,
    { navigation: [], actions: createElement(ThemeSelector, { value: 'system', onChange() {} }) },
    createElement(BootstrapPage)))

  assert.match(html, /href="#contenu"[^>]*>Aller au contenu principal/)
  assert.match(html, /<main id="contenu" tabindex="-1"/)
  assert.match(html, /aria-haspopup="dialog"/)
  assert.match(html, /<dialog[^>]+aria-labelledby=/)
  assert.match(html, /<label for="([^"]+)">Libellé d’exemple<\/label><input[^>]+id="\1"/)
  for (const value of ['system', 'light', 'dark']) assert.match(html, new RegExp(`<option value="${value}"`))
  assert.match(html, /aria-pressed="false"/)
  assert.match(renderToStaticMarkup(createElement(LoadingState, { label: 'Chargement' })), /role="status"/)
})

test('La préférence est validée, persistée et appliquée avec un repli système', async (context) => {
  const vite = await createServer({ server: { middlewareMode: true, ws: false } })
  context.after(() => vite.close())

  const { applyTheme, readTheme, saveTheme, themeStorageKey } = await vite.ssrLoadModule('/src/app/theme/preference.ts')
  const storage = new Map()
  const getStorage = () => ({ getItem: storage.get.bind(storage), setItem: storage.set.bind(storage) })
  const root = { dataset: {} }

  assert.equal(readTheme(getStorage), 'system')
  for (const preference of ['light', 'dark', 'system']) {
    saveTheme(getStorage, preference)
    assert.equal(readTheme(getStorage), preference)
    applyTheme(root, preference)
    assert.equal(root.dataset.theme, preference === 'system' ? undefined : preference)
  }

  storage.set(themeStorageKey, 'invalide')
  assert.equal(readTheme(getStorage), 'system')
  const blockedStorage = () => { throw new Error('Stockage indisponible') }
  assert.equal(readTheme(blockedStorage), 'system')
  assert.doesNotThrow(() => saveTheme(blockedStorage, 'dark'))
})

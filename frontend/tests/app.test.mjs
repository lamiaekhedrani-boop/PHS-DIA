import assert from 'node:assert/strict'
import test from 'node:test'
import { createElement } from 'react'
import { renderToStaticMarkup } from 'react-dom/server'
import { createServer } from 'vite'

test('L’interface initiale affiche le titre et le statut en français', async (context) => {
  const vite = await createServer({ server: { middlewareMode: true, ws: false } })
  context.after(() => vite.close())

  const { App } = await vite.ssrLoadModule('/src/app/App.tsx')
  const html = renderToStaticMarkup(createElement(App))

  assert.match(html, /<main\b/)
  assert.match(html, /<h1 id="bootstrap-title">PHS-DIA<\/h1>/)
  assert.match(html, /Interface initialisée/)
})

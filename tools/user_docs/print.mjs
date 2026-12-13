// Impression d'un fichier local; aucune connexion à l'application ou à Keycloak.
import { chromium } from '../../frontend/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
import { writeFileSync, mkdirSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import path from 'node:path'
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..')
const browser = await chromium.launch({ headless: true })
try {
  const page = await browser.newPage({ viewport: { width: 1000, height: 1400 } })
  const blocked = []
  await page.route(/^https?:/, route => { blocked.push(route.request().url()); return route.abort() })
  await page.goto('file:///tmp/phs-user-docs-html/GUIDE_UTILISATEUR.html')
  await page.evaluate(() => document.fonts.ready)
  const checks = await page.evaluate(() => ({
    headings: document.querySelectorAll('h1').length,
    images: [...document.images].map(i => ({ source: i.getAttribute('src'), loaded: i.complete && i.naturalWidth > 0 })),
    figures: document.querySelectorAll('figure').length,
    overflow: document.documentElement.scrollWidth > innerWidth,
    tables: [...document.querySelectorAll('table')].map(t => ({
      columns: t.querySelectorAll('thead th').length,
      bodyColumns: [...t.querySelectorAll('tbody tr')].map(tr => tr.cells.length),
    })),
  }))
  assert.equal(checks.headings, 1)
  assert.ok(checks.images.every(i => i.loaded))
  assert.equal(checks.images.length, 4)
  assert.equal(checks.figures, 4)
  assert.ok(!checks.overflow)
  assert.ok(checks.tables.every(t => t.bodyColumns.every(n => n === t.columns)))
  assert.equal(blocked.length, 0, 'La page documentaire ne doit contenir aucune ressource HTTP.')
  await page.pdf({ path: path.join(root, 'docs/GUIDE_UTILISATEUR.pdf'), format: 'A4',
    printBackground: true, displayHeaderFooter: true, headerTemplate: '<span></span>',
    footerTemplate: '<div style="font-size:8px;width:100%;text-align:center;color:#475569">PHS-DIA · Guide utilisateur · Lot8D · <span class="pageNumber"></span> / <span class="totalPages"></span></div>' })
  mkdirSync('/tmp/phs-user-docs-html/review', { recursive: true })
  await page.screenshot({ path: '/tmp/phs-user-docs-html/review/preview.png' })
  writeFileSync(path.join(root, 'docs/demonstration/pdf_checks.json'), JSON.stringify({ ...checks, blockedHttpRequests: blocked.length }, null, 2) + '\n')
  console.log(JSON.stringify({ images: checks.images.length, figures: checks.figures, overflow: checks.overflow, httpRequests: blocked.length }))
} finally { await browser.close() }

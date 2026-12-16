// Chromium local fourni par le frontend; aucune requête HTTP autorisée.
import { chromium } from '../../frontend/node_modules/playwright/index.mjs'
import { fileURLToPath } from 'node:url'
import path from 'node:path'
import assert from 'node:assert/strict'
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'../..')
const browser=await chromium.launch({headless:true})
try {
 for(const name of ['SRS_PHS-DIA_v2.0','SDD_PHS-DIA_v2.0']) {
  const page=await browser.newPage()
  await page.route(/^https?:/,route=>route.abort())
  await page.goto(`file:///tmp/phs-design-html/${name}.html`)
  await page.evaluate(()=>document.fonts.ready)
  assert.ok(await page.evaluate(()=>Array.from(document.images).every(i=>i.complete&&i.naturalWidth>0)))
  await page.pdf({path:path.join(root,'docs/specifications',name+'.pdf'),format:'A4',printBackground:true,displayHeaderFooter:true,headerTemplate:'<span></span>',footerTemplate:'<div style="font-size:8px;width:100%;text-align:center;color:#475569">PHS-DIA — v2.0 — Documentation locale · <span class="pageNumber"></span> / <span class="totalPages"></span></div>'})
  await page.close()
 }
} finally {await browser.close()}
console.log('Deux PDF locaux générés; accès HTTP bloqué.')

// Rendu et contrôles locaux uniquement; tout accès HTTP est bloqué.
import {chromium} from '../../frontend/node_modules/playwright/index.mjs'
import {writeFileSync,mkdirSync} from 'node:fs'
import path from 'node:path'
import {fileURLToPath} from 'node:url'
import assert from 'node:assert/strict'
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'../..')
const browser=await chromium.launch({headless:true})
try {
 const page=await browser.newPage({viewport:{width:1000,height:1400}})
 await page.route(/^https?:/,r=>r.abort())
 await page.goto('file:///tmp/phs-ml-html/study.html')
 await page.evaluate(()=>document.fonts.ready)
 const result=await page.evaluate(()=>({images:[...document.images].map(i=>({src:i.getAttribute('src'),ok:i.complete&&i.naturalWidth>0})),h1:document.querySelectorAll('h1').length,overflow:document.documentElement.scrollWidth>innerWidth}))
 assert.ok(result.images.every(i=>i.ok));assert.equal(result.h1,1);assert.ok(!result.overflow)
 await page.pdf({path:path.join(root,'docs/ml_scientific/ML_SCIENTIFIC_STUDY.pdf'),format:'A4',printBackground:true,displayHeaderFooter:true,headerTemplate:'<span></span>',footerTemplate:'<div style="font-size:8px;width:100%;text-align:center;color:#475569">PHS-DIA · Lot8C · Documentation scientifique · <span class="pageNumber"></span> / <span class="totalPages"></span></div>'})
 mkdirSync('/tmp/phs-ml-html/review',{recursive:true})
 await page.screenshot({path:'/tmp/phs-ml-html/review/cover.png'})
 writeFileSync(path.join(root,'docs/ml_scientific/tables/pdf_render_checks.json'),JSON.stringify(result,null,2)+'\n')
 console.log(JSON.stringify(result))
}finally{await browser.close()}

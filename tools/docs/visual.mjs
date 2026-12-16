// Inspection SVG locale, aucune requête HTTP.
import { chromium } from '../../frontend/node_modules/playwright/index.mjs'
import {readdirSync,mkdirSync,writeFileSync} from 'node:fs'
import {fileURLToPath} from 'node:url'
import path from 'node:path'
import assert from 'node:assert/strict'
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'../../docs/design/rendered')
mkdirSync('/tmp/lot8b-images',{recursive:true})
const b=await chromium.launch({headless:true});const results=[]
try {
 const p=await b.newPage({viewport:{width:1800,height:1000}})
 await p.route(/^https?:/,r=>r.abort())
 for(const f of readdirSync(root).filter(x=>x.endsWith('.svg'))) {
  await p.goto('file://'+root+'/'+f)
  const r=await p.evaluate(()=>{
   const els=[...document.querySelectorAll('text')].filter(e=>e.textContent.trim())
   const boxes=els.map(e=>{const r=e.getBoundingClientRect();return {x:r.x,y:r.y,w:r.width,h:r.height}})
   let overlaps=0
   for(let i=0;i<boxes.length;i++) for(let j=i+1;j<boxes.length;j++) {
    const a=boxes[i],b=boxes[j]
    if(Math.min(a.x+a.w,b.x+b.w)-Math.max(a.x,b.x)>2 && Math.min(a.y+a.h,b.y+b.h)-Math.max(a.y,b.y)>2) overlaps++
   }
   return {texts:els.length,overlaps,error:document.documentElement.textContent.includes('Syntax Error?')}
  })
  await p.locator('svg').screenshot({path:'/tmp/lot8b-images/'+f.replace('.svg','.png')})
  results.push({file:f,...r})
 }
} finally {await b.close()}
writeFileSync('/tmp/lot8b-visual.json',JSON.stringify(results,null,2))
console.log(JSON.stringify(results.filter(x=>x.overlaps||x.error)))
console.log('SVG inspected',results.length)

assert.equal(results.length,28)
assert.ok(results.every(r=>r.overlaps===0&&!r.error),"Erreurs ou chevauchements de texte SVG détectés")

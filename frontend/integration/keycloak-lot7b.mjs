// Recette ciblée exclusivement sur la copie isolée du Lot 7B.
import assert from 'node:assert/strict'
import { Buffer } from 'node:buffer'
import { createHmac, randomBytes } from 'node:crypto'
import process from 'node:process'
import { URL } from 'node:url'
import console from 'node:console'
import { setTimeout as delay } from 'node:timers/promises'
import { chromium } from 'playwright'
const base = process.env.PHS_PUBLIC_ORIGIN || 'http://localhost:8080'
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


const browser = await chromium.launch({headless:true})
const tokens = new Map()
async function page() {
 const p = await (await browser.newContext()).newPage()
 p.on('response', async r => {
  if (r.url().endsWith('/protocol/openid-connect/token') && r.ok()) {
   const body = await r.json(); if(body.access_token) tokens.set(p,body.access_token)
  }
 })
 return p
}
async function api(p,path,method='GET',data) {
 const r=await p.request.fetch(base+'/api'+path,{method,data,headers:{Authorization:'Bearer '+tokens.get(p)}})
 return r
}
async function login(p,name,password,secret,enroll=false) {
 await p.goto(base)
 await p.locator('#username').waitFor()
 const url=new URL(p.url())
 assert.equal(url.searchParams.get('code_challenge_method'),'S256')
 assert.equal(url.searchParams.get('response_type'),'code')
 await p.locator('link[href$="/css/phs-dia.css"]').waitFor({state:'attached'})
 await p.locator('#username').fill(name);await p.locator('#password').fill(password)
 await p.locator('#kc-login').click()
 let changed=password, key=secret
 for(let i=0;i<5;i++) {
  const next=p.locator('#password-new,#mode-manual,#kc-totp-secret-key,#otp').or(p.locator('main h1')).first()
  await next.waitFor()
  if(await p.locator('#password-new').isVisible()) {
   changed='N1!'+randomBytes(24).toString('hex')
   await p.locator('#password-new').fill(changed);await p.locator('#password-confirm').fill(changed)
  } else if(await p.locator('#mode-manual').isVisible() || await p.locator('#kc-totp-secret-key').isVisible()) {
   assert.ok(enroll)
   if(await p.locator('#mode-manual').isVisible()) await p.locator('#mode-manual').click()
   key=await p.locator('#kc-totp-secret-key').innerText()
   await p.locator('#totp').fill(totp(key))
   if(await p.locator('#userLabel').isVisible()) await p.locator('#userLabel').fill('Recette Lot7B.1')
  } else if(await p.locator('#otp').isVisible()) {
   assert.ok(key)
   const correct=totp(key),wrong=String((Number(correct)+1)%1000000).padStart(6,'0')
   await p.locator('#otp').fill(wrong)
   await p.locator('form input[type=submit], form button[type=submit]').first().click()
   await p.getByText(/code d.authentification est invalide/).waitFor()
   assert.ok(await p.locator('#otp').isVisible())
   await p.locator('#otp').fill(totp(key))
  } else break
  await p.locator('form input[type=submit], form button[type=submit]').first().click()
 }
 await p.getByRole('heading',{name:/Supervision de la sécurité|Tableau de bord hospitalier/}).waitFor()
 for(let i=0;i<50 && !tokens.has(p);i++) await delay(100)
 assert.equal((await api(p,'/auth/me')).status(),200)
 return {password:changed,secret:key}
}
try {
 const root=await page()
 await login(root,process.env.PHS_ADMIN_USERNAME,process.env.PHS_ADMIN_PASSWORD,process.env.PHS_ADMIN_TOTP)
 console.log('preserved ADMIN_SYS: PKCE, theme, wrong OTP rejected, correct OTP accepted')
 for(const role of ['ADMIN_SYS','ADMIN_HOSP']) {
  const username='lot7b1-'+role.toLowerCase()+'-'+randomBytes(4).toString('hex')
  const profile={username,email:username+'@example.org',firstName:'Recette',lastName:'Lot7B',role}
  const created=await api(root,'/users','POST',profile)
  assert.equal(created.status(),201)
  const data=await created.json(),id=data.account.id
  const p=await page(),credentials=await login(p,username,data.temporaryPassword,undefined,true)
  console.log(role+': initial MFA enrollment and API access 200')
  await delay(31000-Date.now()%30000)
  const again=await page();await login(again,username,credentials.password,credentials.secret)
  console.log(role+': enrolled login and invalid OTP refusal verified')
  assert.equal((await api(root,'/users/'+id,'PUT',{...profile,role:'ASSISTANT'})).status(),200)
  assert.equal((await api(again,'/auth/me')).status(),401)
  assert.equal((await api(root,'/users/'+id,'PUT',profile)).status(),200)
  assert.equal((await api(root,'/users/'+id+'/status','PUT',{active:false})).status(),200)
  assert.equal((await api(root,'/users/'+id+'/status','PUT',{active:true})).status(),200)
  assert.equal((await api(root,'/users/'+id+'/status','PUT',{active:false})).status(),200)
  console.log(role+': role changes, revocation, disable, unblock verified; test account left disabled')
 }
 const status=await api(root,'/audit/collection-status'); assert.equal(status.status(),200)
 const state=await status.json();assert.equal(state.available,true)
 const logs=await api(root,'/audit/authentication?paged=true&limit=10');assert.equal(logs.status(),200)
 const integrity=await api(root,'/audit/integrity');assert.equal((await integrity.json()).valid,true)
 await root.reload();await root.getByRole('heading',{name:'Supervision de la sécurité',exact:true}).waitFor()
 console.log('collection status available, audit API 200, integrity valid, dashboard displayed')
} finally {await browser.close()}

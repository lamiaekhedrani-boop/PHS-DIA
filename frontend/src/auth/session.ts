import Keycloak from 'keycloak-js'

const home = new URL('/', window.location.origin).href
const logoutMarker = 'phs-dia:deconnexion'
const returnRoute = 'phs-dia:route'
const authChannel = typeof BroadcastChannel === 'function' ? new BroadcastChannel('phs-dia:session') : undefined

export const session = new Keycloak({
  url: new URL('/iam', home).href,
  realm: 'phs-dia',
  clientId: 'phs-web',
})

let initialization: Promise<boolean> | undefined
let refreshing: Promise<string> | undefined
let generation = 0

authChannel?.addEventListener('message', event => {
  if (event.data === 'logout') void clearSession()
})

export async function clearSession() {
  generation++
  await session.clearToken()
}

export function initializeSession() {
  if (!initialization) {
    const loggedOut = sessionStorage.getItem(logoutMarker)
    sessionStorage.removeItem(logoutMarker)
    initialization = session.init({
      flow: 'standard',
      pkceMethod: 'S256',
      checkLoginIframe: true,
      redirectUri: home,
    }).then(async authenticated => {
      if (authenticated) {
        const route = sessionStorage.getItem(returnRoute)
        sessionStorage.removeItem(returnRoute)
        if (route?.startsWith('#/')) window.history.replaceState(window.history.state, '', route)
      } else if (!loggedOut) {
        // Une redirection de premier niveau permet à Keycloak de vérifier son cookie SSO.
        await signIn()
      }
      return authenticated
    })
  }
  return initialization
}

export function signIn() {
  if (window.location.hash.startsWith('#/')) sessionStorage.setItem(returnRoute, window.location.hash)
  return session.login({ redirectUri: home, locale: 'fr' })
}

export function accessToken(minValidity = 30): Promise<string> {
  if (!session.token || !session.authenticated) return Promise.reject(new Error('Votre session a expiré.'))
  if (!refreshing) {
    const started = generation
    refreshing = session.updateToken(minValidity).then(() => {
      if (!session.token || started !== generation) throw new Error('Votre session a expiré.')
      return session.token
    }).catch(async () => {
      await clearSession()
      throw new Error('Votre session a expiré. Veuillez vous reconnecter.')
    }).finally(() => { refreshing = undefined })
  }
  return refreshing
}

export async function signOut() {
  const endpoint = session.createLogoutUrl({ redirectUri: home })
  sessionStorage.setItem(logoutMarker, '1')
  sessionStorage.removeItem(returnRoute)
  authChannel?.postMessage('logout')
  await clearSession()
  window.location.replace(endpoint)
}

import Keycloak from 'keycloak-js'

const home = new URL('/', window.location.origin).href
const logoutMarker = 'phs-dia:deconnexion'

export const session = new Keycloak({
  url: new URL('/iam', home).href,
  realm: 'phs-dia',
  clientId: 'phs-web',
})

let initialization: Promise<boolean> | undefined

export function initializeSession() {
  if (!initialization) {
    const loggedOut = sessionStorage.getItem(logoutMarker)
    sessionStorage.removeItem(logoutMarker)
    initialization = session.init({
      flow: 'standard',
      pkceMethod: 'S256',
      checkLoginIframe: false,
      redirectUri: home,
    }).then(async authenticated => {
      if (!authenticated && !loggedOut) await signIn()
      return authenticated
    })
  }
  return initialization
}

export function signIn() {
  return session.login({ redirectUri: home, prompt: 'login', locale: 'fr' })
}

export async function signOut() {
  const endpoint = session.createLogoutUrl({ redirectUri: home })
  sessionStorage.setItem(logoutMarker, '1')
  await session.clearToken()
  window.location.replace(endpoint)
}

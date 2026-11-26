import type { Role } from '../types/security'

export const securityNavigation = [
  { href: '#/dashboard', label: 'Tableau de bord', icon: '◈' },
  { href: '#/users', label: 'Comptes', icon: '◉' },
  { href: '#/auth', label: 'Événements Keycloak', icon: '↳' },
  { href: '#/audit', label: 'Traçabilité métier', icon: '≡' },
  { href: '#/alerts', label: 'Alertes', icon: '△' },
  { href: '#/models', label: 'Modèles de détection', icon: '◇' },
]

export const demoActors: Record<Role, string> = {
  ADMIN_SYS: 'demo-1-1', ADMIN_HOSP: 'demo-2-1', ASSISTANT: 'demo-3-1', MEDECIN: 'demo-4-1',
}

export function workspaceLocation() {
  const [path = 'dashboard', query] = (globalThis.location?.hash.slice(2) || 'dashboard').split('?')
  return { path, params: new URLSearchParams(query) }
}

export const administrativeNavigation = [
  { href: '#/dashboard', label: 'Tableau de bord', icon: '◈' },
  { href: '#/patients', label: 'Dossiers administratifs', icon: '▤' },
  { href: '#/assignments', label: 'Affectations', icon: '↳' },
]

export const clinicalNavigation = [
  { href: '#/dashboard', label: 'Tableau de bord', icon: '◈' },
  { href: '#/clinical-patients', label: 'Mes patients', icon: '▤' },
]

import type { Role } from '../types/security'

export const securityNavigation = [
  { href: '#/dashboard', label: 'Tableau de bord', icon: 'dashboard' },
  { href: '#/users', label: 'Comptes', icon: 'users' },
  { href: '#/auth', label: 'Événements Keycloak', icon: 'calendar' },
  { href: '#/audit', label: 'Traçabilité métier', icon: 'file' },
  { href: '#/alerts', label: 'Alertes', icon: 'alert' },
  { href: '#/models', label: 'Modèles de détection', icon: 'settings' },
] as const

export const demoActors: Record<Role, string> = {
  ADMIN_SYS: 'demo-1-1', ADMIN_HOSP: 'demo-2-1', ASSISTANT: 'demo-3-1', MEDECIN: 'demo-4-1',
}

export function workspaceLocation() {
  const [path = 'dashboard', query] = (globalThis.location?.hash.startsWith('#/') ? globalThis.location.hash.slice(2) : 'dashboard').split('?')
  return { path: path || 'dashboard', params: new URLSearchParams(query) }
}

export const administrativeNavigation = [
  { href: '#/dashboard', label: 'Tableau de bord', icon: 'dashboard' },
  { href: '#/patients', label: 'Dossiers administratifs', icon: 'file' },
  { href: '#/assignments', label: 'Affectations', icon: 'calendar' },
] as const

export const clinicalNavigation = [
  { href: '#/dashboard', label: 'Tableau de bord', icon: 'dashboard' },
  { href: '#/clinical-patients', label: 'Mes patients', icon: 'file' },
] as const

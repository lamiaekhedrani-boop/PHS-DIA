import type { Role } from '../types/security'

export const roleLabels: Record<Role, string> = {
  ADMIN_SYS: 'Administrateur système',
  ADMIN_HOSP: 'Administrateur hospitalier',
  ASSISTANT: 'Assistant administratif',
  MEDECIN: 'Médecin',
}

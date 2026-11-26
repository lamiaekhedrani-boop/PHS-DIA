import { useEffect, useState } from 'react'
import { roleLabels } from '../auth/roles'
import { AppShell } from '../components/layout/AppShell'
import styles from '../components/ui/Workspace.module.css'
import { createPatientStore } from '../mocks/patients'
import { createSecurityStore } from '../mocks/security'
import { AlertsPage } from '../pages/alerts/AlertsPage'
import { AuditPage } from '../pages/audit/AuditPage'
import { SecurityDashboard } from '../pages/dashboard/SecurityDashboard'
import { ModelsPage } from '../pages/ml/ModelsPage'
import { UsersPage } from '../pages/users/UsersPage'
import { AssignmentsPage } from '../pages/assignments/AssignmentsPage'
import { PatientsPage } from '../pages/patients/PatientsPage'
import { administrativeNavigation, demoActors, securityNavigation, workspaceLocation } from '../routes/workspace'
import type { Role } from '../types/security'

export default function DemoWorkspace({ actions }: { actions: React.ReactNode }) {
  const [store] = useState(createSecurityStore)
  const [patientStore] = useState(() => createPatientStore(
    store.forActor({ role: 'ADMIN_SYS', id: demoActors.ADMIN_SYS }).accounts, store.log,
  ))
  const [role, setRole] = useState<Role>('ADMIN_SYS')
  const [route, setRoute] = useState(workspaceLocation)
  const [, setRevision] = useState(0)
  const refresh = () => setRevision(value => value + 1)

  useEffect(() => {
    const navigate = () => {
      if (window.location.hash.startsWith('#/')) setRoute(workspaceLocation())
    }
    window.addEventListener('hashchange', navigate)
    return () => window.removeEventListener('hashchange', navigate)
  }, [])

  const service = store.forActor({ role, id: demoActors[role] })
  const user = route.params.get('user') ?? ''
  const patientId = route.params.get('patient') ?? ''
  const patientService = patientStore.forActor({ role, id: demoActors[role] })
  const security = role === 'ADMIN_SYS'
  const pages = security ? {
    dashboard: <SecurityDashboard service={service} />,
    users: <UsersPage service={service} refresh={refresh} />,
    auth: <AuditPage authentication key={user} service={service} user={user} />,
    audit: <AuditPage authentication={false} service={service} user={user} />,
    alerts: <AlertsPage service={service} refresh={refresh} />,
    models: <ModelsPage service={service} refresh={refresh} />,
  } : {
    dashboard: <PatientsPage service={patientService} refresh={refresh} dashboard personal={role === 'ASSISTANT'} />,
    patients: <PatientsPage service={patientService} refresh={refresh} dashboard={false} personal={role === 'ASSISTANT'} />,
    assignments: <AssignmentsPage key={patientId} service={patientService} patientId={patientId} refresh={refresh} />,
  }
  const page = Object.hasOwn(pages, route.path) ? pages[route.path as keyof typeof pages] : <h1>Page indisponible pour ce rôle</h1>

  return <AppShell navigation={security ? securityNavigation : administrativeNavigation} actions={<div className={styles.actions}>{actions}
    <label className={styles.role}>Rôle de démo<select value={role} onChange={event => {
      setRole(event.target.value as Role)
      window.location.hash = '/dashboard'
      setRoute({ path: 'dashboard', params: new URLSearchParams() })
    }}>
      {(['ADMIN_SYS', 'ADMIN_HOSP', 'ASSISTANT'] as const).map(value => <option key={value} value={value}>{roleLabels[value]}</option>)}
    </select></label>
  </div>}>
    <div className={styles.stack}>
      <div className={styles.notice}>Démonstration locale · Données synthétiques · {roleLabels[role]}</div>
      <section key={`${role}:${route.path}`} className={styles.stack}>{page}</section>
    </div>
  </AppShell>
}

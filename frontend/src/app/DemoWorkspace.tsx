import { useEffect, useState } from 'react'
import { roleLabels } from '../auth/roles'
import { AppShell } from '../components/layout/AppShell'
import styles from '../components/ui/Workspace.module.css'
import { createSecurityStore } from '../mocks/security'
import { AlertsPage } from '../pages/alerts/AlertsPage'
import { AuditPage } from '../pages/audit/AuditPage'
import { SecurityDashboard } from '../pages/dashboard/SecurityDashboard'
import { ModelsPage } from '../pages/ml/ModelsPage'
import { UsersPage } from '../pages/users/UsersPage'
import { demoActors, securityNavigation, workspaceLocation } from '../routes/workspace'
import type { Role } from '../types/security'

export default function DemoWorkspace({ actions }: { actions: React.ReactNode }) {
  const [store] = useState(createSecurityStore)
  const [role] = useState<Role>('ADMIN_SYS')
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
  const pages = {
    dashboard: <SecurityDashboard service={service} />,
    users: <UsersPage service={service} refresh={refresh} />,
    auth: <AuditPage authentication key={user} service={service} user={user} />,
    audit: <AuditPage authentication={false} service={service} user={user} />,
    alerts: <AlertsPage service={service} refresh={refresh} />,
    models: <ModelsPage service={service} refresh={refresh} />,
  }
  const page = Object.hasOwn(pages, route.path) ? pages[route.path as keyof typeof pages] : <h1>Page indisponible pour ce rôle</h1>

  return <AppShell navigation={securityNavigation} actions={<div className={styles.actions}>{actions}</div>}>
    <div className={styles.stack}>
      <div className={styles.notice}>Démonstration locale · Données synthétiques · {roleLabels[role]}</div>
      <section key={route.path} className={styles.stack}>{page}</section>
    </div>
  </AppShell>
}

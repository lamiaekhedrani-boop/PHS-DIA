import { useEffect, useMemo, useState } from 'react'
import { roleLabels } from '../auth/roles'
import { WorkspaceShell } from '../components/layout/WorkspaceShell'
import { AppShell } from '../components/layout/AppShell'
import { ThemeSelector } from '../components/ui/ThemeSelector'
import { BootstrapPage } from '../pages/bootstrap/BootstrapPage'
import { bootstrapNavigation } from '../routes/bootstrapNavigation'
import { useTheme } from './theme/useTheme'
import { ProfilePage, SettingsPage } from '../pages/profile/ProfilePages'
import { PageTitle } from '../components/ui/Workspace'
import styles from '../components/ui/Workspace.module.css'
import { createPatientStore } from '../mocks/patients'
import { createRecordStore } from '../mocks/records'
import { createSecurityStore } from '../mocks/security'
import { AlertsPage } from '../pages/alerts/AlertsPage'
import { AuditPage } from '../pages/audit/AuditPage'
import { AdminDashboard } from '../pages/dashboard/AdminDashboard'
import { DoctorDashboard } from '../pages/dashboard/DoctorDashboard'
import { SecurityDashboard } from '../pages/dashboard/SecurityDashboard'
import { ModelsPage } from '../pages/ml/ModelsPage'
import { UsersPage } from '../pages/users/UsersPage'
import { AssignmentsPage } from '../pages/assignments/AssignmentsPage'
import { PatientsPage } from '../pages/patients/PatientsPage'
import { DoctorPatientsPage } from '../pages/records/DoctorPatientsPage'
import { MedicalRecordPage } from '../pages/records/MedicalRecordPage'
import { administrativeNavigation, clinicalNavigation, demoActors, securityNavigation, workspaceLocation } from '../routes/workspace'
import type { Role } from '../types/security'

function loadRole(): Role {
  try {
    const role = sessionStorage.getItem('phs-dia-demo-role')
    if (role && Object.hasOwn(demoActors, role)) return role as Role
  } catch { /* Le stockage peut être indisponible. */ }
  return 'ADMIN_SYS'
}

export default function DemoWorkspace() {
  const theme = useTheme()
  const [store] = useState(createSecurityStore)
  const [patientStore] = useState(() => createPatientStore(
    store.forActor({ role: 'ADMIN_SYS', id: demoActors.ADMIN_SYS }).accounts, store.log,
  ))
  const [recordStore] = useState(() => createRecordStore(
    patientStore, store.forActor({ role: 'ADMIN_SYS', id: demoActors.ADMIN_SYS }).accounts, store.log,
  ))
  const [role, setRole] = useState(loadRole)
  const [route, setRoute] = useState(() => {
    const location = workspaceLocation()
    if (['#apercu', '#composants'].includes(window.location.hash)) return { ...location, path: 'composants' }
    return location
  })
  const [, setRevision] = useState(0)
  const refresh = () => setRevision(value => value + 1)

  useEffect(() => {
    const navigate = () => {
      if (!window.location.hash || window.location.hash.startsWith('#/')) {
        setRoute(workspaceLocation())
        window.scrollTo({ top: 0, behavior: 'instant' })
        document.getElementById('contenu')?.focus({ preventScroll: true })
      }
    }
    window.addEventListener('hashchange', navigate)
    return () => window.removeEventListener('hashchange', navigate)
  }, [])

  const service = store.forActor({ role, id: demoActors[role] })
  const user = route.params.get('user') ?? ''
  const patientId = route.params.get('patient') ?? ''
  const patientService = patientStore.forActor({ role, id: demoActors[role] })
  const security = role === 'ADMIN_SYS'
  const clinical = role === 'MEDECIN'
  const recordService = useMemo(() => recordStore({ role, id: demoActors[role] }), [recordStore, role])
  const pages = security ? {
    dashboard: <SecurityDashboard service={service} />,
    users: <UsersPage service={service} refresh={refresh} />,
    auth: <AuditPage authentication key={user} service={service} user={user} />,
    audit: <AuditPage authentication={false} service={service} user={user} />,
    alerts: <AlertsPage key={route.params.get('alert')} initialAlert={route.params.get('alert') ?? ''} service={service} refresh={refresh} />,
    models: <ModelsPage service={service} refresh={refresh} />,
  } : clinical ? {
    dashboard: <DoctorDashboard service={recordService} />,
    'clinical-patients': <DoctorPatientsPage service={recordService} />,
    records: <MedicalRecordPage key={patientId} service={recordService} patientId={patientId} doctorId={demoActors.MEDECIN} entryId={route.params.get('entry') ?? ''} />,
  } : {
    dashboard: <AdminDashboard service={patientService} personal={role === 'ASSISTANT'} />,
    patients: <PatientsPage key={route.params.toString()} create={route.params.get('create') === '1'} patientId={patientId} service={patientService} refresh={refresh} personal={role === 'ASSISTANT'} />,
    assignments: <AssignmentsPage key={patientId} service={patientService} patientId={patientId} refresh={refresh} />,
  }
  const account = store.forActor({ role: 'ADMIN_SYS', id: demoActors.ADMIN_SYS }).accounts()
    .find(item => item.id === demoActors[role])
  const active = account?.status === 'Actif' && account.role === role
  const profile = {
    name: account ? `${account.firstName} ${account.lastName}` : 'Profil de démonstration',
    initials: account ? `${account.firstName[0] ?? ''}${account.lastName[0] ?? ''}`.toUpperCase() : 'PD',
    role: roleLabels[role],
  }

  function changeRole(value: Role) {
    try { sessionStorage.setItem('phs-dia-demo-role', value) } catch { /* Sélection disponible en mémoire. */ }
    setRole(value)
    window.location.hash = '/dashboard'
  }

  if (route.path === 'composants') return <AppShell navigation={bootstrapNavigation} actions={<ThemeSelector value={theme.preference} onChange={theme.changePreference} />}>
    <BootstrapPage />
  </AppShell>

  const personalPages: Record<string, React.ReactNode> = {
    profile: <ProfilePage account={account} />,
    settings: <SettingsPage {...theme} role={role} changeRole={changeRole} />,
    logout: <PageTitle title="Déconnexion" description="La déconnexion sera disponible après le raccordement de Keycloak." />,
  }
  const businessPages: Record<string, React.ReactNode> = pages
  const page = Object.hasOwn(personalPages, route.path) ? personalPages[route.path]
    : !active ? <h1>Profil de démonstration indisponible</h1>
    : Object.hasOwn(businessPages, route.path) ? businessPages[route.path] : <h1>Page indisponible pour ce rôle</h1>

  return <WorkspaceShell account={profile} current={`#/${route.path}`} navigation={security ? securityNavigation : clinical ? clinicalNavigation : administrativeNavigation}>
    <section key={`${role}:${route.path}`} className={styles.stack}>{page}</section>
  </WorkspaceShell>
}

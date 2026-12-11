import { loadSecurity } from '../api/securityBackend'
import { AlertsPage } from '../pages/alerts/AlertsPage'
import { AuditPage } from '../pages/audit/AuditPage'
import { ModelsPage } from '../pages/ml/ModelsPage'
import { loadPatients, loadRecords } from '../api/business'
import type { PatientService } from '../api/patients'
import type { RecordService } from '../api/records'
import { PatientsPage } from '../pages/patients/PatientsPage'
import { AssignmentsPage } from '../pages/assignments/AssignmentsPage'
import { DoctorPatientsPage } from '../pages/records/DoctorPatientsPage'
import { MedicalRecordPage } from '../pages/records/MedicalRecordPage'
import { SecurityDashboard } from '../pages/dashboard/SecurityDashboard'
import { AdminDashboard } from '../pages/dashboard/AdminDashboard'
import { DoctorDashboard } from '../pages/dashboard/DoctorDashboard'
import { ProfilePage, SettingsPage } from '../pages/profile/ProfilePages'
import { administrativeNavigation, clinicalNavigation, securityNavigation, workspaceLocation } from '../routes/workspace'
import { useTheme } from './theme/useTheme'
import { useEffect, useState } from 'react'
import { fetchAccounts, fetchIdentity, saveAccount, setAccountStatus } from '../api/accounts'
import { roleLabels } from '../auth/roles'
import { initializeSession, session, signIn, signOut } from '../auth/session'
import { WorkspaceShell } from '../components/layout/WorkspaceShell'
import { Button } from '../components/ui/Button'
import { LoadingState } from '../components/ui/LoadingState'
import { Notice, PageTitle } from '../components/ui/Workspace'
import styles from '../components/ui/Workspace.module.css'
import { UsersPage } from '../pages/users/UsersPage'
import type { Account } from '../types/security'

export default function ConnectedWorkspace() {
  const [account, setAccount] = useState<Account>()
  const [accounts, setAccounts] = useState<Account[]>()
  const [message, setMessage] = useState('')
  const [securityData, setSecurityData] = useState<Awaited<ReturnType<typeof loadSecurity>>>()
  const [securityError, setSecurityError] = useState('')
  const [accountsError, setAccountsError] = useState('')
  const [path, setPath] = useState(workspaceLocation)
  const theme = useTheme()
  const [patients, setPatients] = useState<PatientService>()
  const [records, setRecords] = useState<RecordService>()
  const [businessError, setBusinessError] = useState('')
  const role = account?.role

  useEffect(() => {
    if (!role || role === 'ADMIN_SYS') return
    let mounted = true
    const load = async () => {
      if (role === 'MEDECIN') {
        const result = await loadRecords()
        if (mounted) setRecords(result)
      } else {
        const result = await loadPatients()
        if (mounted) setPatients(result)
      }
    }
    void load().catch(() => { if (mounted) setBusinessError('Le service de données est actuellement indisponible.') })
    return () => { mounted = false }
  }, [role])


  useEffect(() => {
    let mounted = true
    function updatePath() {
      setPath(workspaceLocation())
      window.scrollTo({ top: 0, behavior: 'instant' })
      document.getElementById('contenu')?.focus({ preventScroll: true })
    }
    function endSession() {
      if (!mounted) return
      setAccount(undefined)
      setAccounts(undefined)
      setSecurityData(undefined)
      setPatients(undefined)
      setRecords(undefined)
      setBusinessError('')
      setMessage('Votre session a expiré. Veuillez vous reconnecter.')
    }
    session.onAuthLogout = endSession
    window.addEventListener('hashchange', updatePath)
    void initializeSession().then(async authenticated => {
      if (!mounted) return
      updatePath()
      if (!authenticated) {
        setMessage('Connectez-vous pour accéder à votre espace.')
        return
      }
      const identity = await fetchIdentity()
      if (mounted && session.authenticated) setAccount(identity)
    }).catch(() => {
      if (mounted) setMessage(current => current || 'Le service de connexion est indisponible.')
    })
    return () => {
      mounted = false
      window.removeEventListener('hashchange', updatePath)
    }
  }, [])

  useEffect(() => {
    if (!account) return
    // Un onglet inactif ne prolonge pas la durée de vie SSO.
    const verify = () => {
      if (document.visibilityState === 'visible') void fetchIdentity().catch(() => undefined)
    }
    document.addEventListener('visibilitychange', verify)
    return () => {
      document.removeEventListener('visibilitychange', verify)
    }
  }, [account])

  const admin = account?.role === 'ADMIN_SYS'

  useEffect(() => {
    if (!admin) return
    let mounted = true
    void fetchAccounts().then(result => {
      if (mounted) setAccounts(result)
    }).catch((error: unknown) => {
      if (mounted) setAccountsError(error instanceof Error ? error.message : 'Liste des comptes indisponible.')
    })
    return () => { mounted = false }
  }, [admin])

  useEffect(() => {
    if (!admin || !accounts) return
    let mounted = true
    void loadSecurity(accounts).then(result => {
      if (mounted) setSecurityData(result)
    }).catch(() => {
      if (mounted) setSecurityError('Le service de sécurité est actuellement indisponible.')
    })
    return () => { mounted = false }
  }, [admin, accounts, path.path])

  if (!account) return <main id="contenu" tabIndex={-1} className={styles.access}>
    <h1>Accès protégé</h1>
    {message ? <>
      <p role="status">{message}</p>
      <Button onClick={() => void signIn().catch(() => setMessage('Le service de connexion est indisponible.'))}>Se connecter</Button>
    </> : <LoadingState label="Connexion à Keycloak" />}
  </main>

  const clinical = account.role === 'MEDECIN'
  const navigation = admin ? securityNavigation : clinical ? clinicalNavigation : administrativeNavigation
  const current = `#/${path.path}`
  const refreshSecurity = async () => setSecurityData(await loadSecurity(accounts ?? []))
  const refreshCollection = () => {
    void refreshSecurity().catch(() => {
      setSecurityData(current => current && { ...current, authenticationAvailable: false })
    })
  }
  const dashboard = admin ? <SecurityDashboard authenticationAvailable={securityData?.authenticationAvailable ?? false} {...(securityData ?? {})} {...(accounts ? { accounts } : {})} refresh={refreshCollection} />
    : clinical ? <DoctorDashboard {...(records ? { service: records } : {})} />
      : <AdminDashboard personal={account.role === 'ASSISTANT'} {...(patients ? { service: patients } : {})} />
  const security = admin ? securityData?.service : undefined
  const user = path.params.get('user') ?? ''
  const alert = path.params.get('alert') ?? ''
  const patientId = path.params.get('patient') ?? ''
  const refreshPatients = async () => setPatients(await loadPatients())
  const clinicalService = records && {
    ...records,
    async save(...args: Parameters<RecordService['save']>) {
      await records.save(...args)
      setRecords(await loadRecords())
    },
  }
  const unavailable = navigation.find(link => link.href === current)?.label
    ?? (clinical && path.path === 'records' ? 'Dossier médical' : undefined)

  return <WorkspaceShell account={{
    name: `${account.firstName} ${account.lastName}`,
    initials: `${account.firstName[0]}${account.lastName[0]}`,
    role: roleLabels[account.role],
  }} navigation={navigation} current={current} demo={false} logout={() => { void signOut() }}>
    <div className={styles.stack}>
      {path.path === 'users' && admin ? <>
        <Notice value={accountsError ? { error: true, message: accountsError } : undefined} />
        <UsersPage demo={false} service={{ accounts: () => accounts ?? [], saveAccount, setAccountStatus }} refresh={async () => {
          setAccounts(await fetchAccounts())
          setAccountsError('')
        }} />
      </> : path.path === 'profile' ? <ProfilePage account={account} />
        : path.path === 'settings' ? <SettingsPage {...theme} />
        : path.path === 'dashboard' ? dashboard
        : security && path.path === 'auth' ? <>
          <Notice value={!securityData?.authenticationAvailable ? { error: true, message: 'La collecte Keycloak est actuellement indisponible.' } : undefined} />
          <AuditPage key={user} service={security} authentication user={user} />
        </>
        : security && path.path === 'audit' ? <AuditPage key={user} service={security} authentication={false} user={user} />
        : security && path.path === 'alerts' ? <AlertsPage key={alert} service={security} refresh={refreshSecurity} initialAlert={alert} />
        : security && path.path === 'models' ? <ModelsPage service={security} refresh={refreshSecurity} />
        : patients && !admin && !clinical && path.path === 'patients'
          ? <PatientsPage key={path.params.toString()} service={patients} refresh={refreshPatients}
              create={path.params.get('create') === '1'} patientId={patientId} personal={role === 'ASSISTANT'} />
        : patients && !admin && !clinical && path.path === 'assignments'
          ? <AssignmentsPage key={patientId} service={patients} refresh={refreshPatients} patientId={patientId} />
        : records && clinical && path.path === 'clinical-patients' ? <DoctorPatientsPage service={records} />
        : clinicalService && clinical && path.path === 'records'
          ? <MedicalRecordPage key={patientId} service={clinicalService} patientId={patientId}
              doctorId={account.id} entryId={path.params.get('entry') ?? ''} />
        : unavailable ? <PageTitle title={unavailable} description={(admin ? securityError : businessError) || 'Chargement des données…'} />
        : <PageTitle title="Page indisponible" />}
    </div>
  </WorkspaceShell>
}

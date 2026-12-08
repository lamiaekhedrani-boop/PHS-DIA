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
  const [accountsError, setAccountsError] = useState('')
  const [path, setPath] = useState(workspaceLocation)
  const theme = useTheme()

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
      setMessage('Votre session a expiré. Veuillez vous reconnecter.')
    }
    session.onTokenExpired = () => { void session.clearToken() }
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
  const dashboard = admin ? <SecurityDashboard {...(accounts ? { accounts } : {})} />
    : clinical ? <DoctorDashboard /> : <AdminDashboard personal={account.role === 'ASSISTANT'} />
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
        : unavailable ? <PageTitle title={unavailable} description="Le service de données est actuellement indisponible." />
        : <PageTitle title="Page indisponible" />}
    </div>
  </WorkspaceShell>
}

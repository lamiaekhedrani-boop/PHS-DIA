import { useEffect, useState } from 'react'
import { fetchAccounts, fetchIdentity, saveAccount, setAccountStatus } from '../api/accounts'
import { roleLabels } from '../auth/roles'
import { initializeSession, session, signIn, signOut } from '../auth/session'
import { WorkspaceShell } from '../components/layout/WorkspaceShell'
import { Button } from '../components/ui/Button'
import { Card } from '../components/ui/Card'
import { LoadingState } from '../components/ui/LoadingState'
import { Notice, PageTitle } from '../components/ui/Workspace'
import styles from '../components/ui/Workspace.module.css'
import { UsersPage } from '../pages/users/UsersPage'
import type { Account } from '../types/security'

export default function ConnectedWorkspace() {
  const [account, setAccount] = useState<Account>()
  const [accounts, setAccounts] = useState<Account[]>([])
  const [message, setMessage] = useState('')
  const [accountsError, setAccountsError] = useState('')
  const [path, setPath] = useState(window.location.hash || '#/dashboard')

  useEffect(() => {
    let mounted = true
    function updatePath() { setPath(window.location.hash || '#/dashboard') }
    function endSession() {
      if (!mounted) return
      setAccount(undefined)
      setAccounts([])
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

  const navigation = [
    { label: 'Tableau de bord', href: '#/dashboard', icon: 'dashboard' },
    ...(admin ? [{ label: 'Comptes utilisateurs', href: '#/users', icon: 'users' } as const] : []),
  ] as const

  return <WorkspaceShell account={{
    name: `${account.firstName} ${account.lastName}`,
    initials: `${account.firstName[0]}${account.lastName[0]}`,
    role: roleLabels[account.role],
  }} navigation={navigation} current={path} demo={false} logout={() => { void signOut() }}>
    <div className={styles.stack}>
      {path === '#/users' && admin ? <>
        <Notice value={accountsError ? { error: true, message: accountsError } : undefined} />
        <UsersPage demo={false} service={{ accounts: () => accounts, saveAccount, setAccountStatus }} refresh={async () => {
          setAccounts(await fetchAccounts())
          setAccountsError('')
        }} />
      </> : path === '#/profile' ? <>
        <PageTitle title="Mon profil" />
        <Card><p>{account.firstName} {account.lastName}</p><p>{account.email}</p><p>{roleLabels[account.role]}</p></Card>
      </> : path === '#/dashboard' ? <>
        <PageTitle title="Tableau de bord" />
        <Card><h2>{roleLabels[account.role]}</h2>
          {admin && <a href="#/users">Gérer les comptes utilisateurs</a>}
        </Card>
      </> : <PageTitle title="Page indisponible" />}
    </div>
  </WorkspaceShell>
}

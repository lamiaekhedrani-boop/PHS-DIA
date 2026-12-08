import { RowActions } from '../../components/ui/RowActions'
import { SearchField } from '../../components/ui/SearchField'
import { useState } from 'react'
import { roleLabels } from '../../auth/roles'
import { Badge } from '../../components/ui/Badge'
import { Button } from '../../components/ui/Button'
import { Card } from '../../components/ui/Card'
import { DataTable, Field, Modal, Notice, PageTitle } from '../../components/ui/Workspace'
import styles from '../../components/ui/Workspace.module.css'
import { useAction } from '../../hooks/useAction'
import type { Account, AccountInput } from '../../types/security'
import { normalizeSearch } from '../../utils/format'

type AccountService = {
  accounts(): readonly Account[]
  saveAccount(input: AccountInput, id?: string): void | string | Promise<void | string>
  setAccountStatus(id: string, status: Account['status']): void | Promise<void>
}

export function UsersPage({ service, refresh, demo = true }: {
  service: AccountService
  refresh: () => void | Promise<void>
  demo?: boolean
}) {
  const [editor, setEditor] = useState<Account | 'new'>()
  const [confirm, setConfirm] = useState<{ user: Account; deactivate: boolean }>()
  const [temporaryPassword, setTemporaryPassword] = useState<string>()
  const [search, setSearch] = useState('')
  const { notice, pending, run } = useAction(refresh)
  return <>
    <PageTitle title="Comptes utilisateurs" description="Gérez les profils, leurs rôles et l’état de leurs accès." actions={<Button onClick={() => setEditor('new')}>Créer un compte</Button>} />
    <Notice value={editor || confirm ? undefined : notice} />
    <Card>
      <div className={styles.filters}><SearchField label="Rechercher un compte" value={search} onChange={setSearch} />
        {search && <Button variant="secondary" onClick={() => setSearch('')}>Réinitialiser</Button>}</div>
      <DataTable key={search} label="Comptes utilisateurs" columns={['Identifiant', 'Nom', 'Rôle', 'État', 'Actions']} rows={service.accounts()
        .filter(user => normalizeSearch(`${user.username} ${user.firstName} ${user.lastName} ${user.email}`).includes(normalizeSearch(search)))
        .map(user => ({ id: user.id, cells: [user.username, `${user.firstName} ${user.lastName}`, roleLabels[user.role],
          <Badge tone={user.status === 'Actif' ? 'success' : 'neutral'}>{user.status}</Badge>,
          <RowActions label={`Actions pour ${user.username}`}><Button variant="secondary" onClick={() => setEditor(user)}>Modifier</Button>
            {user.status !== 'Synchronisation requise' && <Button variant="secondary" onClick={() => setConfirm({ user, deactivate: user.status === 'Actif' })}>{user.status === 'Actif' ? 'Désactiver' : 'Débloquer'}</Button>}
            {!demo && user.status === 'Actif' && <Button variant="secondary" onClick={() => setConfirm({ user, deactivate: false })}>Débloquer</Button>}
            {demo && <a href={`#/auth?user=${encodeURIComponent(user.id)}`}>Événements</a>}</RowActions>] }))} />
    </Card>
    <Card><h2>Rôles et permissions</h2><dl>
      <dt>{roleLabels.ADMIN_SYS}</dt><dd>Comptes, sécurité, audit, alertes et modèles.</dd>
      <dt>{roleLabels.ADMIN_HOSP}</dt><dd>Tous les dossiers administratifs et leurs affectations.</dd>
      <dt>{roleLabels.ASSISTANT}</dt><dd>Ses dossiers administratifs et leurs affectations.</dd>
      <dt>{roleLabels.MEDECIN}</dt><dd>Dossiers médicaux des patients affectés et modification de ses propres entrées.</dd>
    </dl></Card>
    {editor && <Modal title={editor === 'new' ? 'Créer un compte' : 'Modifier le compte'} close={() => setEditor(undefined)}>
      <Notice value={notice?.error ? notice : undefined} />
      <form className={styles.stack} onSubmit={event => {
        event.preventDefault()
        const data = new FormData(event.currentTarget)
        const input = {
          username: String(data.get('username')).trim(), email: String(data.get('email')).trim(),
          firstName: String(data.get('firstName')).trim(), lastName: String(data.get('lastName')).trim(),
          role: data.get('role') as AccountInput['role'],
        }
        void run(async () => {
          const password = await service.saveAccount(input, editor === 'new' ? undefined : editor.id)
          if (password) {
            setEditor(undefined)
            setTemporaryPassword(password)
          }
        }, 'Compte enregistré.', () => setEditor(undefined))
      }}>
        {([['username', 'Identifiant'], ['email', 'Adresse e-mail'], ['firstName', 'Prénom'], ['lastName', 'Nom']] as const).map(([key, label]) =>
          <Field key={key} label={label}><input name={key} required maxLength={120} pattern={key === 'email' ? undefined : '.*\\S.*'} type={key === 'email' ? 'email' : 'text'} defaultValue={editor === 'new' ? '' : editor[key]} /></Field>,
        )}
        <Field label="Rôle"><select name="role" defaultValue={editor === 'new' ? 'ASSISTANT' : editor.role}>
          {Object.entries(roleLabels).map(([key, label]) => <option key={key} value={key}>{label}</option>)}
        </select></Field>
        <Button type="submit" disabled={pending}>Enregistrer le compte</Button>
      </form>
    </Modal>}
    {temporaryPassword && <Modal title="Mot de passe temporaire" close={() => setTemporaryPassword(undefined)}>
      <p>Transmettez ce mot de passe par un canal sécurisé. Keycloak demandera de le changer à la première connexion.</p>
      <Field label="Mot de passe temporaire"><input value={temporaryPassword} readOnly /></Field>
      <Button onClick={() => setTemporaryPassword(undefined)}>Terminer</Button>
    </Modal>}
    {confirm && <Modal title={confirm.deactivate ? 'Désactiver le compte' : 'Débloquer le compte'} close={() => setConfirm(undefined)}>
      <p>Confirmer cette action pour {confirm.user.username} ?</p><Notice value={notice?.error ? notice : undefined} />
      <Button disabled={pending} onClick={() => void run(() => service.setAccountStatus(confirm.user.id, confirm.deactivate ? 'Désactivé' : 'Actif'),
        'État du compte mis à jour.', () => setConfirm(undefined))}>Confirmer</Button>
    </Modal>}
  </>
}

import accountStyles from './Account.module.css'
import { Badge } from '../../components/ui/Badge'
import type { ThemePreference } from '../../app/theme/preference'
import { roleLabels } from '../../auth/roles'
import { Card } from '../../components/ui/Card'
import { ThemeSelector } from '../../components/ui/ThemeSelector'
import { Field, PageTitle } from '../../components/ui/Workspace'
import type { Account, Role } from '../../types/security'

export function ProfilePage({ account }: { account: Account | undefined }) {
  return <><PageTitle title="Mon profil" description="Informations du compte." />
    <Card>{account ? <dl>
      <dt>Nom</dt><dd>{account.firstName} {account.lastName}</dd>
      <dt>Identifiant</dt><dd>{account.username}</dd><dt>Adresse e-mail</dt><dd>{account.email}</dd>
      <dt>Rôle</dt><dd>{roleLabels[account.role]}</dd><dt>État</dt><dd>{account.status}</dd>
    </dl> : <p>Profil indisponible.</p>}</Card></>
}

export function SettingsPage({ preference, changePreference, role, changeRole }: {
  preference: ThemePreference; changePreference: (value: ThemePreference) => void; role?: Role; changeRole?: (role: Role) => void
}) {
  return <><PageTitle title="Paramètres" description="Personnalisez votre espace de travail." />
    <Card><h2>Apparence</h2><ThemeSelector value={preference} onChange={changePreference} /></Card>
    {changeRole && <Card><h2>Démonstration locale</h2><p>Les données de cet espace sont synthétiques.</p>
      <Field label="Rôle de démo"><select name="demo-role" value={role} onChange={event => changeRole(event.target.value as Role)}>
        {Object.entries(roleLabels).map(([value, label]) => <option key={value} value={value}>{label}</option>)}
      </select></Field>
    </Card>}</>
}

export function AccountPage({ account, preference, changePreference, preferencesOnly }: {
  account: Account
  preference: ThemePreference
  changePreference: (value: ThemePreference) => void
  preferencesOnly: boolean
}) {
  return <>
    <PageTitle title={preferencesOnly ? 'Préférences' : 'Mon compte'} />
    {!preferencesOnly && <>
      <Card className={accountStyles.identity}>
        <span aria-hidden="true">{account.firstName[0]}{account.lastName[0]}</span>
        <div><h2>{account.firstName} {account.lastName}</h2><p>{roleLabels[account.role]}</p></div>
      </Card>
      <div className={accountStyles.panels}>
        <Card><h2>Informations du compte</h2>
          <dl className={accountStyles.details}>
            <div><dt>Identifiant professionnel</dt><dd>{account.username}</dd></div>
            <div><dt>Adresse e-mail</dt><dd>{account.email}</dd></div>
            <div><dt>Rôle</dt><dd>{roleLabels[account.role]}</dd></div>
            <div><dt>État du compte</dt><dd><Badge tone={account.status === 'Actif' ? 'success' : 'neutral'}>{account.status}</Badge></dd></div>
          </dl>
        </Card>
        <Card><h2>Sécurité</h2><p>L’authentification est gérée par Keycloak. Les changements de compte passent par l’administration système.</p></Card>
      </div>
    </>}
    <Card><h2>Préférences d’affichage</h2>
      <fieldset className={accountStyles.themes}><legend>Thème</legend>
        {([['system', 'Système'], ['light', 'Clair'], ['dark', 'Sombre']] as const).map(([key, label]) =>
          <label key={key} className={accountStyles.theme} data-theme-preview={key}>
            <span className={accountStyles.preview} aria-hidden="true" />
            <span><input type="radio" name="theme" checked={preference === key} onChange={() => changePreference(key)} /> {label}</span>
          </label>)}
      </fieldset>
    </Card>
  </>
}

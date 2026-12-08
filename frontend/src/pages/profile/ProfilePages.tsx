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

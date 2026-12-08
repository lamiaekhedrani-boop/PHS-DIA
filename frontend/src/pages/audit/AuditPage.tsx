import { Button } from '../../components/ui/Button'
import { SearchField } from '../../components/ui/SearchField'
import { useState } from 'react'
import type { SecurityService } from '../../api/security'
import { Card } from '../../components/ui/Card'
import { DataTable, Field, PageTitle } from '../../components/ui/Workspace'
import styles from '../../components/ui/Workspace.module.css'
import { displayDate, normalizeSearch } from '../../utils/format'

export function AuditPage({ service, authentication, user }: { service: SecurityService; authentication: boolean; user: string }) {
  const [search, setSearch] = useState(user)
  const [date, setDate] = useState('')
  const [action, setAction] = useState('')
  const title = authentication ? 'Événements Keycloak' : 'Traçabilité métier'
  const events = authentication ? service.events() : service.audit()
  return <>
    <PageTitle title={title} description="Filtrez le journal par utilisateur, date ou action." />
    <Card>
      <div className={styles.filters}>
        <SearchField label="Utilisateur ou cible" value={search} onChange={setSearch} />
        <Field label="Date (UTC)"><input type="date" value={date} onChange={event => setDate(event.target.value)} /></Field>
        <Field label="Action"><select value={action} onChange={event => setAction(event.target.value)}><option value="">Toutes</option>
          {[...new Set(events.map(item => item.action))].sort().map(value => <option key={value}>{value}</option>)}</select></Field>
        {(search || date || action) && <Button variant="secondary" onClick={() => { setSearch(''); setDate(''); setAction('') }}>Réinitialiser</Button>}
      </div>
      <DataTable key={JSON.stringify([search, date, action])} label={title} columns={['Date', 'Utilisateur', 'Action', 'Cible', 'Résultat', 'Adresse IP']} rows={events
        .filter(item => (!action || item.action === action) && item.date.startsWith(date) && normalizeSearch(`${item.actor} ${item.target}`).includes(normalizeSearch(search)))
        .map(item => ({ id: item.id, cells: [displayDate(item.date), item.actor, item.action, item.target, item.result ?? '—', item.ip ?? '—'] }))} />
    </Card>
  </>
}

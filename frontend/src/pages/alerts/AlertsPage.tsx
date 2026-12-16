import { useState } from 'react'
import type { SecurityService } from '../../api/security'
import { SeverityBadge } from '../../components/ui/SeverityBadge'
import { Badge } from '../../components/ui/Badge'
import { Button } from '../../components/ui/Button'
import { Card } from '../../components/ui/Card'
import { DataTable, Field, Modal, Notice, PageTitle } from '../../components/ui/Workspace'
import styles from '../../components/ui/Workspace.module.css'
import { useAction } from '../../hooks/useAction'
import { displayDate } from '../../utils/format'

export function AlertsPage({ service, refresh, initialAlert }: { service: SecurityService; refresh: () => void | Promise<void>; initialAlert: string }) {
  const [selected, setSelected] = useState(initialAlert)
  const [severity, setSeverity] = useState('')
  const [rule, setRule] = useState('')
  const [date, setDate] = useState('')
  const { notice, pending, run } = useAction(refresh)
  const alerts = service.alerts()
  const events = new Map(service.events().map(event => [event.id, event]))
  const detail = alerts.find(alert => alert.id === selected)
  const source = detail && events.get(detail.eventId)
  return <>
    <PageTitle title="Alertes de sécurité" description="Consultez et acquittez les alertes générées." />
    <Notice value={detail ? undefined : notice} />
    <Card><div className={styles.filters}>
      <Field label="Sévérité"><select value={severity} onChange={event => setSeverity(event.target.value)}><option value="">Toutes</option>
        {['Haute', 'Moyenne', 'Faible'].map(label => <option key={label}>{label}</option>)}</select></Field>
      <Field label="Déclencheur"><select value={rule} onChange={event => setRule(event.target.value)}><option value="">Tous</option>
        {[...new Set(alerts.map(alert => alert.rule))].map(label => <option key={label}>{label}</option>)}</select></Field>
      <Field label="Date (UTC)"><input type="date" value={date} onChange={event => setDate(event.target.value)} /></Field>
      {(severity || rule || date) && <Button variant="secondary" onClick={() => { setSeverity(''); setRule(''); setDate('') }}>Réinitialiser</Button>}
    </div>
    <DataTable key={JSON.stringify([severity, rule, date])} label="Alertes" columns={['Identifiant', 'Sévérité', 'Déclencheur', 'Date', 'État', 'Détail']} rows={alerts
      .filter(alert => (!severity || alert.severity === severity) && (!rule || alert.rule === rule) && (!date || (alert.date ?? events.get(alert.eventId)?.date)?.startsWith(date)))
      .map(alert => {
        const occurredAt = alert.date ?? events.get(alert.eventId)?.date
        return { id: alert.id, cells: [alert.id, <SeverityBadge severity={alert.severity} />,
        alert.rule, occurredAt ? displayDate(occurredAt) : 'Indisponible', <Badge tone={alert.handledAt ? 'success' : 'neutral'}>{alert.handledAt ? 'Traitée' : 'À traiter'}</Badge>,
        <Button variant="secondary" onClick={() => setSelected(alert.id)}>Consulter</Button>] }
      })} /></Card>
    {detail && <Modal title={`Alerte ${detail.id}`} close={() => setSelected('')}>
      <dl><dt>Déclencheur</dt><dd>{detail.rule}</dd><dt>Sévérité</dt><dd>{detail.severity}</dd>
        <dt>Événement source</dt><dd>{detail.eventId} {source && `· ${source.action} · ${displayDate(source.date)}`}</dd>
        <dt>Utilisateur</dt><dd>{detail.actor ?? source?.actor ?? 'Indisponible'}</dd>
        {detail.score != null && <><dt>Score du modèle</dt><dd>{detail.score.toFixed(4)}</dd></>}
        <dt>État</dt><dd>{detail.handledAt ? `Traitée le ${displayDate(detail.handledAt)}` : 'À traiter'}</dd></dl>
      <Notice value={notice?.error ? notice : undefined} />
      {!detail.handledAt && <Button disabled={pending} onClick={() => void run(() => service.acknowledge(detail.id), 'Alerte acquittée.', () => setSelected(''))}>Acquitter l’alerte</Button>}
    </Modal>}
  </>
}

import type { SecurityService } from '../../api/security'
import { ActivityChart, DonutChart } from '../../components/charts/ActivityCharts'
import { Badge } from '../../components/ui/Badge'
import { Button } from '../../components/ui/Button'
import { Card } from '../../components/ui/Card'
import { SeverityBadge } from '../../components/ui/SeverityBadge'
import { DataTable, Metrics, PageTitle } from '../../components/ui/Workspace'
import type { Alert } from '../../types/security'
import { displayDate } from '../../utils/format'
import { lastSevenDays } from './dashboardDates'
import styles from './Dashboard.module.css'

const severity: { label: Alert['severity']; tone: 'danger' | 'warning' | 'neutral' }[] = [
  { label: 'Haute', tone: 'danger' }, { label: 'Moyenne', tone: 'warning' }, { label: 'Faible', tone: 'neutral' },
]

export function SecurityDashboard({ service, accounts, authenticationAvailable = true, authenticationLastSuccess, refresh }: {
  authenticationAvailable?: boolean
  authenticationLastSuccess?: string | null
  service?: SecurityService
  accounts?: ReturnType<SecurityService["accounts"]>
  refresh?: () => void
}) {
  const events = (service?.events() ?? [])
  const activeModel = service?.models().find(model => model.status === 'Actif')
  const alerts = (service?.alerts() ?? [])
  const success = events.filter(item => item.action === 'Connexion réussie').length
  const days = lastSevenDays()
  const sources = new Map(events.map(event => [event.id, event]))
  const recent = [...alerts].sort((a, b) => (sources.get(b.eventId)?.date ?? '').localeCompare(sources.get(a.eventId)?.date ?? '')).slice(0, 5)

  return <>
    <PageTitle title="Supervision de la sécurité" description="Suivez les accès, les événements d’authentification et les alertes." />
    {refresh && <Card>
      <p role="status">{authenticationAvailable ? 'Collecte Keycloak disponible.' : 'Collecte Keycloak indisponible.'}
        {' '}{authenticationLastSuccess ? `Dernière collecte réussie : ${displayDate(authenticationLastSuccess)}.` : 'Dernière collecte réussie inconnue.'}</p>
      <p>{service ? activeModel ? `Modèle actif : Isolation Forest v${activeModel.version}.` : 'Aucun modèle actif. Les règles déterministes restent disponibles.' : 'État du modèle indisponible.'}</p>
      <Button variant="secondary" onClick={refresh}>Actualiser le statut de la collecte</Button>
    </Card>}
    <Metrics items={[
      ['Comptes actifs', (service?.accounts() ?? accounts)?.filter(item => item.status === 'Actif').length ?? '—', 'users'],
      ['Connexions réussies', service && authenticationAvailable ? success : '—', 'check'], ['Échecs de connexion', service && authenticationAvailable ? events.filter(item => item.action === 'Échec de connexion').length : '—', 'shield'],
      ['Alertes à traiter', service ? alerts.filter(item => !item.handledAt).length : '—', 'alert'],
    ]} />
    <div className={styles.panels}>
      <Card className={styles.panel}>
        <div className={styles.heading}><div><h2>Activité d’authentification</h2><p>Sept derniers jours · UTC</p></div></div>
        {service && authenticationAvailable ? <ActivityChart labels={days.map(day => day.label)} series={['Connexion réussie', 'Échec de connexion'].map(label => ({
          label, values: days.map(day => events.filter(item => item.date.startsWith(day.key) && item.action === label).length),
        }))} /> : <p>Journal d’authentification indisponible.</p>}
      </Card>
      <Card className={styles.panel}>
        <div className={styles.heading}><div><h2>Sévérité des alertes</h2><p>Répartition des alertes</p></div></div>
        {service ? <DonutChart items={severity.map(item => ({ ...item, count: alerts.filter(alert => alert.severity === item.label).length }))} /> : <p>Alertes indisponibles.</p>}
      </Card>
    </div>
    <Card><div className={styles.heading}><h2>Alertes récentes</h2><a href="#/alerts">Toutes les alertes</a></div>
      {service ? <DataTable label="Alertes récentes" columns={['Alerte', 'Sévérité', 'Date de l’événement', 'État', 'Détail']} rows={recent.map(alert => {
        const source = sources.get(alert.eventId)
        return { id: alert.id, cells: [alert.rule, <SeverityBadge severity={alert.severity} />, source ? displayDate(source.date) : 'Indisponible',
          <Badge tone={alert.handledAt ? 'success' : 'neutral'}>{alert.handledAt ? 'Traitée' : 'À traiter'}</Badge>,
          <a href={`#/alerts?alert=${encodeURIComponent(alert.id)}`} aria-label={`Voir l’alerte ${alert.id}`}>Consulter</a>] }
      })} /> : <p>Alertes récentes indisponibles.</p>}
    </Card>
  </>
}

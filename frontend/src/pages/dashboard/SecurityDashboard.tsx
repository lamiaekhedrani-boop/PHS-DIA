import type { SecurityService } from '../../api/security'
import { Bars } from '../../components/charts/Bars'
import { Badge } from '../../components/ui/Badge'
import { Card } from '../../components/ui/Card'
import { DataTable, Metrics, PageTitle } from '../../components/ui/Workspace'
import styles from '../../components/ui/Workspace.module.css'

export function SecurityDashboard({ service }: { service: SecurityService }) {
  const events = service.events()
  const alerts = service.alerts()
  const success = events.filter(item => item.action === 'Connexion réussie').length
  const days = [...new Set(events.map(item => item.date.slice(0, 10)))].reverse()
  const formatter = new Intl.DateTimeFormat('fr-FR', { day: 'numeric', month: 'short', timeZone: 'UTC' })
  return <>
    <PageTitle title="Tableau de bord de sécurité" description="Suivez l’activité d’authentification et les alertes simulées." />
    <Metrics items={[
      ['Comptes actifs', service.accounts().filter(item => item.status === 'Actif').length],
      ['Connexions réussies', success], ['Échecs de connexion', events.length - success],
      ['Alertes à traiter', alerts.filter(item => !item.handledAt).length],
    ]} />
    <div className={styles.grid}>
      <Bars title="Connexions réussies par jour" values={days.map(day => ({
        label: formatter.format(new Date(day)),
        count: events.filter(item => item.date.startsWith(day) && item.action === 'Connexion réussie').length,
      }))} />
      <Bars title="Échecs par jour" values={days.map(day => ({
        label: formatter.format(new Date(day)), tone: 'échecs',
        count: events.filter(item => item.date.startsWith(day) && item.action === 'Échec de connexion').length,
      }))} />
      <Bars title="Alertes par sévérité" values={['Haute', 'Moyenne', 'Faible'].map(label => ({ label, count: alerts.filter(item => item.severity === label).length }))} />
    </div>
    <Card><div className={styles.row}><h2>Alertes simulées</h2><a href="#/alerts">Consulter les alertes</a></div>
      <DataTable label="Alertes simulées" columns={['Identifiant', 'Déclencheur', 'Sévérité', 'État']} rows={alerts.map(alert => ({
        id: alert.id, cells: [alert.id, alert.rule, alert.severity, <Badge tone={alert.handledAt ? 'success' : 'neutral'}>{alert.handledAt ? 'Traitée' : 'À traiter'}</Badge>],
      }))} />
    </Card>
  </>
}

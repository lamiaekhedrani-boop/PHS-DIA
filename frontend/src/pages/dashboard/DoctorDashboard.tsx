import type { RecordService } from '../../api/records'
import { ActivityChart } from '../../components/charts/ActivityCharts'
import { Card } from '../../components/ui/Card'
import { Metrics, PageTitle } from '../../components/ui/Workspace'
import { displayDate } from '../../utils/format'
import { lastSevenDays } from './dashboardDates'
import styles from './Dashboard.module.css'

export function DoctorDashboard({ service }: { service?: RecordService }) {
  const patients = (service?.patients() ?? [])
  const entries = (service?.authoredActivity() ?? [])
  const days = lastSevenDays()
  const range = new Set(days.map(day => day.key))
  return <>
    <PageTitle title="Tableau de bord médical" description="Consultez vos affectations actives et votre activité de rédaction." actions={<a href="#/clinical-patients">Ouvrir Mes patients</a>} />
    <Metrics items={[
      ['Patients actuellement affectés', service ? patients.length : '—', 'users'],
      ['Nouvelles affectations actives · 7 jours', service ? patients.filter(item => range.has(item.assignedAt.slice(0, 10))).length : '—', 'calendar'],
      ['Mes entrées sur dossiers affectés', service ? entries.length : '—', 'file'],
    ]} />
    <div className={styles.panels}>
      <Card className={styles.panel}><div className={styles.heading}><div><h2>Mon activité de rédaction</h2><p>Sept derniers jours · UTC</p></div></div>
        {service ? <ActivityChart labels={days.map(day => day.label)} series={[{ label: 'Entrées rédigées', values: days.map(day => entries.filter(item => item.createdAt.startsWith(day.key)).length) }]} /> : <p>Activité de rédaction indisponible.</p>}
      </Card>
      <Card><div className={styles.heading}><h2>Dernières affectations</h2></div>
        {!service ? <p>Affectations indisponibles.</p> : patients.length ? <ul className={styles.recent}>{patients.slice(0, 4).map(item => <li key={item.id}>
          <div><strong>{item.firstName} {item.lastName}</strong><span>{displayDate(item.assignedAt)}</span></div>
          <a href={`#/records?patient=${encodeURIComponent(item.id)}`}>Dossier</a>
        </li>)}</ul> : <p>Aucune affectation active.</p>}
      </Card>
    </div>
    <Card><div className={styles.heading}><h2>Mes dernières entrées médicales</h2></div>
      {!service ? <p>Entrées médicales indisponibles.</p> : entries.length ? <ul className={styles.recent}>{entries.slice(0, 4).map(item => <li key={item.id}>
        <div><strong>{item.kind} · {item.patientId}</strong><span>{displayDate(item.createdAt)}</span></div>
        <a href={`#/records?patient=${encodeURIComponent(item.patientId)}&entry=${encodeURIComponent(item.id)}`}>Voir dans le dossier</a>
      </li>)}</ul> : <p>Aucune entrée personnelle sur les dossiers affectés.</p>}
    </Card>
  </>
}

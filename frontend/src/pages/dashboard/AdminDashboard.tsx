import type { PatientService } from '../../api/patients'
import { Card } from '../../components/ui/Card'
import { Metrics, PageTitle } from '../../components/ui/Workspace'
import { displayDate } from '../../utils/format'
import styles from './Dashboard.module.css'

export function AdminDashboard({ service, personal, loading = false }: { service?: PatientService; personal: boolean; loading?: boolean }) {
  const patients = (service?.list() ?? [])
  const latest = [...patients].sort((a, b) => b.createdAt.localeCompare(a.createdAt)).slice(0, 4)
  const groups = patients.map(patient => ({ patient, assignments: (service?.assignments(patient.id) ?? []) }))
  const assigned = groups.filter(group => group.assignments.some(item => !item.end)).length
  const assignments = groups.flatMap(({ patient, assignments }) => assignments.map(item => ({ ...item, patient, date: item.end ?? item.start })))
    .sort((a, b) => b.date.localeCompare(a.date)).slice(0, 4)
  const services = personal || !service ? [] : service.targets('service').map(target => ({
    ...target, count: groups.filter(group => group.assignments.some(item => !item.end && item.kind === 'service' && item.targetId === target.id)).length,
  }))
  const quick = <div className={styles.quick}><a href="#/patients?create=1">Créer un dossier</a><a href="#/assignments">Gérer les affectations</a></div>
  return <>
    <PageTitle title={personal ? 'Mon tableau de bord administratif' : 'Tableau de bord hospitalier'}
      description={personal ? 'Retrouvez vos dossiers et les dernières mises à jour de leurs affectations.' : 'Suivez les dossiers et les affectations de l’établissement.'} actions={quick} />
    {loading ? <p role="status">Chargement du tableau de bord…</p> : <>
    <Metrics items={[[personal ? 'Dossiers créés par moi' : 'Dossiers administratifs', service ? patients.length : '—', 'file'],
      ['Patients affectés', service ? assigned : '—', 'users'], ['En attente d’affectation', service ? patients.length - assigned : '—', 'calendar']]} />
    {service && patients.length > assigned && <p><a href="#/patients?assigned=no">Voir les dossiers sans affectation</a></p>}
    <div className={styles.panels}>
      <Card><div className={styles.heading}><h2>Derniers dossiers créés</h2><a href="#/patients">{personal ? 'Mes dossiers' : 'Tous les dossiers'}</a></div>
        {!service ? <p>Dossiers administratifs indisponibles.</p> : latest.length ? <ul className={styles.recent}>{latest.map(item => <li key={item.id}>
          <div><strong>{item.firstName} {item.lastName}</strong><span>{item.id} · {displayDate(item.createdAt)}</span></div>
          <a href={`#/patients?patient=${encodeURIComponent(item.id)}`}>Consulter</a>
        </li>)}</ul> : <p>Aucun dossier créé.</p>}
      </Card>
      <Card><div className={styles.heading}><h2>{personal ? 'Activité de mes dossiers' : 'Affectations récentes'}</h2></div>
        {!service ? <p>Affectations indisponibles.</p> : assignments.length ? <ul className={styles.recent}>{assignments.map(item => <li key={item.id}>
          <div><strong>{item.label}</strong><span>{item.end ? 'Retrait' : 'Affectation'} · {item.patient.id} · {displayDate(item.date)}</span></div>
          <a href={`#/assignments?patient=${encodeURIComponent(item.patient.id)}`}>Voir</a>
        </li>)}</ul> : <p>Aucune affectation enregistrée.</p>}
      </Card>
    </div>
    {!personal && <Card><div className={styles.heading}><div><h2>Patients par service</h2><p>Un patient peut être compté dans plusieurs services.</p></div></div>
      {!service && <p>Répartition indisponible.</p>}<ul className={styles.distribution}>{services.map(item => <li key={item.id}>
        <span>{item.label}</span><strong>{item.count}</strong><meter aria-label={item.label} min={0} max={Math.max(1, patients.length)} value={item.count} />
      </li>)}</ul></Card>}
    </>}
  </>
}

import { useState } from 'react'
import type { RecordService } from '../../api/records'
import { Card } from '../../components/ui/Card'
import { DataTable, Field, Metrics, PageTitle } from '../../components/ui/Workspace'
import styles from '../../components/ui/Workspace.module.css'
import { displayDate, normalizeSearch } from '../../utils/format'

export function DoctorPatientsPage({ service, dashboard }: { service: RecordService; dashboard: boolean }) {
  const [search, setSearch] = useState('')
  const patients = service.patients()
  return <>
    <PageTitle title={dashboard ? 'Tableau de bord médical' : 'Mes patients affectés'} description="Consultez les patients qui vous sont affectés, par date d’affectation décroissante." />
    {dashboard && <Metrics items={[[ 'Patients actuellement affectés', patients.length ]]} />}
    <Card>
      <div className={styles.filters}><Field label="Nom, prénom ou identifiant"><input type="search" value={search} onChange={event => setSearch(event.target.value)} /></Field></div>
      <DataTable key={search} label="Patients affectés" columns={['Dossier', 'Patient', 'Affecté le', 'Dossier médical']} rows={patients
        .filter(item => normalizeSearch(`${item.id} ${item.firstName} ${item.lastName}`).includes(normalizeSearch(search)))
        .map(item => ({ id: item.id, cells: [item.id, `${item.firstName} ${item.lastName}`, displayDate(item.assignedAt),
          <a href={`#/records?patient=${encodeURIComponent(item.id)}`}>Consulter le dossier</a>] }))} />
    </Card>
  </>
}

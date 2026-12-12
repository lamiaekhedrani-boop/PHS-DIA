import { Identifier } from '../../components/ui/Identifier'
import { Button } from '../../components/ui/Button'
import { SearchField } from '../../components/ui/SearchField'
import { useState } from 'react'
import type { RecordService } from '../../api/records'
import { Card } from '../../components/ui/Card'
import { DataTable, PageTitle } from '../../components/ui/Workspace'
import styles from '../../components/ui/Workspace.module.css'
import { displayDate, normalizeSearch } from '../../utils/format'

export function DoctorPatientsPage({ service }: { service: RecordService }) {
  const [search, setSearch] = useState('')
  const patients = service.patients()
  return <>
    <PageTitle title="Mes patients affectés" description="Consultez les patients qui vous sont affectés, par date d’affectation décroissante." />
    <Card>
      <div className={styles.filters}><SearchField label="Nom, prénom ou identifiant" value={search} onChange={setSearch} />{search && <Button variant="secondary" onClick={() => setSearch('')}>Réinitialiser</Button>}</div>
      <DataTable key={search} label="Patients affectés" columns={['Patient', 'Affecté le', 'Dossier médical']} rows={patients
        .filter(item => normalizeSearch(`${item.id} ${item.firstName} ${item.lastName}`).includes(normalizeSearch(search)))
        .map(item => ({ id: item.id, cells: [<div><strong>{item.firstName} {item.lastName}</strong><br /><Identifier value={item.id} /></div>, displayDate(item.assignedAt),
          <a href={`#/records?patient=${encodeURIComponent(item.id)}`}>Consulter le dossier</a>] }))} />
    </Card>
  </>
}

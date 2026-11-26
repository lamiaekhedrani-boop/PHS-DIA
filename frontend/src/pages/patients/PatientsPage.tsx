import { useState } from 'react'
import type { PatientService } from '../../api/patients'
import { Badge } from '../../components/ui/Badge'
import { Button } from '../../components/ui/Button'
import { Card } from '../../components/ui/Card'
import { DataTable, Field, Metrics, Modal, Notice, PageTitle } from '../../components/ui/Workspace'
import styles from '../../components/ui/Workspace.module.css'
import { useAction } from '../../hooks/useAction'
import type { Patient } from '../../types/patients'
import { normalizeSearch } from '../../utils/format'
import { PatientEditor } from './PatientEditor'

export function PatientsPage({ service, refresh, dashboard, personal = false }: { service: PatientService; refresh: () => void; dashboard: boolean; personal?: boolean }) {
  const [editor, setEditor] = useState<Patient | 'new'>()
  const [detail, setDetail] = useState<Patient>()
  const [search, setSearch] = useState('')
  const [status, setStatus] = useState('')
  const { notice, pending, run } = useAction(refresh)
  const patients = service.list()
  const items = patients.map(patient => ({ patient, assignments: service.assignments(patient.id).filter(item => !item.end) }))
  const assigned = items.filter(item => item.assignments.length > 0).length

  return <>
    <PageTitle title={dashboard ? personal ? 'Mon tableau de bord administratif' : 'Tableau de bord hospitalier' : personal ? 'Mes dossiers administratifs' : 'Dossiers administratifs'}
      description={personal ? 'Retrouvez les dossiers que vous avez créés et suivez leurs affectations.' : 'Consultez les dossiers administratifs et suivez les affectations de l’établissement.'} />
    {dashboard && <Metrics items={[[personal ? 'Dossiers créés par moi' : 'Dossiers administratifs', patients.length], ['Patients affectés', assigned], ['En attente d’affectation', patients.length - assigned]]} />}
    <Notice value={editor ? undefined : notice} />
    <Card>
      <div className={styles.filters}>
        <Field label="Nom, prénom ou identifiant"><input type="search" value={search} onChange={event => setSearch(event.target.value)} /></Field>
        <Field label="Affectation"><select value={status} onChange={event => setStatus(event.target.value)}>
          <option value="">Toutes</option><option value="yes">Affectés</option><option value="no">Sans affectation</option>
        </select></Field>
        <Button onClick={() => setEditor('new')}>Créer un dossier</Button>
      </div>
      <DataTable key={JSON.stringify([search, status])} label="Dossiers administratifs" columns={['Dossier', 'Patient', 'Affectations', 'Actions']} rows={items
        .filter(({ patient, assignments }) => (!status || (status === 'yes') === Boolean(assignments.length)) &&
          normalizeSearch(`${patient.id} ${patient.firstName} ${patient.lastName}`).includes(normalizeSearch(search)))
        .map(({ patient, assignments }) => ({ id: patient.id, cells: [patient.id, `${patient.firstName} ${patient.lastName}`,
          <Badge tone={assignments.length ? 'success' : 'neutral'}>{assignments.length ? assignments.map(item => item.label).join(' · ') : 'Sans affectation'}</Badge>,
          <div className={styles.actions}><Button variant="secondary" onClick={() => setDetail(patient)}>Consulter</Button>
            <Button variant="secondary" onClick={() => setEditor(patient)}>Modifier</Button>
            <a href={`#/assignments?patient=${encodeURIComponent(patient.id)}`}>Affectations</a>
          </div>] }))} />
    </Card>
    {editor && <PatientEditor patient={editor} close={() => setEditor(undefined)} pending={pending}
      error={<Notice value={notice?.error ? notice : undefined} />}
      submit={input => void run(() => { service.save(input, editor === 'new' ? undefined : editor.id) }, 'Dossier enregistré.', () => setEditor(undefined))} />}
    {detail && <Modal title={`Dossier ${detail.id}`} close={() => setDetail(undefined)}>
      <dl><dt>Patient</dt><dd>{detail.firstName} {detail.lastName}</dd>
        <dt>Date de naissance</dt><dd>{new Intl.DateTimeFormat('fr-FR', { dateStyle: 'long', timeZone: 'UTC' }).format(new Date(detail.birthDate))}</dd>
        <dt>Sexe</dt><dd>{detail.sex}</dd><dt>Informations administratives</dt><dd>{detail.information || 'Aucune information complémentaire'}</dd></dl>
    </Modal>}
  </>
}

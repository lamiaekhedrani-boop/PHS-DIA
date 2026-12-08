import { RowActions } from '../../components/ui/RowActions'
import { SearchField } from '../../components/ui/SearchField'
import { useState } from 'react'
import type { PatientService } from '../../api/patients'
import { Badge } from '../../components/ui/Badge'
import { Button } from '../../components/ui/Button'
import { Card } from '../../components/ui/Card'
import { DataTable, Field, Modal, Notice, PageTitle } from '../../components/ui/Workspace'
import styles from '../../components/ui/Workspace.module.css'
import { useAction } from '../../hooks/useAction'
import type { Patient } from '../../types/patients'
import { normalizeSearch } from '../../utils/format'
import { PatientEditor } from './PatientEditor'

export function PatientsPage({ service, refresh, create, patientId, personal = false }: { service: PatientService; refresh: () => void | Promise<void>; create: boolean; patientId: string; personal?: boolean }) {
  const [editor, setEditor] = useState<Patient | 'new' | undefined>(() => create ? 'new' : undefined)
  const [detail, setDetail] = useState<Patient | undefined>(() => patientId ? service.list().find(item => item.id === patientId) : undefined)
  const [search, setSearch] = useState('')
  const [status, setStatus] = useState('')
  const { notice, pending, run } = useAction(refresh)
  const patients = service.list()
  const items = patients.map(patient => ({ patient, assignments: service.assignments(patient.id).filter(item => !item.end) }))

  return <>
    <PageTitle title={personal ? 'Mes dossiers administratifs' : 'Dossiers administratifs'}
      description={personal ? 'Retrouvez les dossiers que vous avez créés et suivez leurs affectations.' : 'Consultez les dossiers administratifs et suivez les affectations de l’établissement.'} actions={<Button onClick={() => setEditor('new')}>Créer un dossier</Button>} />
    <Notice value={editor ? undefined : notice} />
    <Card>
      <div className={styles.filters}>
        <SearchField label="Nom, prénom ou identifiant" value={search} onChange={setSearch} />
        <Field label="Affectation"><select value={status} onChange={event => setStatus(event.target.value)}>
          <option value="">Toutes</option><option value="yes">Affectés</option><option value="no">Sans affectation</option>
        </select></Field>
        {(search || status) && <Button variant="secondary" onClick={() => { setSearch(''); setStatus('') }}>Réinitialiser</Button>}
      </div>
      <DataTable key={JSON.stringify([search, status])} label="Dossiers administratifs" columns={['Dossier', 'Patient', 'Affectations', 'Actions']} rows={items
        .filter(({ patient, assignments }) => (!status || (status === 'yes') === Boolean(assignments.length)) &&
          normalizeSearch(`${patient.id} ${patient.firstName} ${patient.lastName}`).includes(normalizeSearch(search)))
        .map(({ patient, assignments }) => ({ id: patient.id, cells: [patient.id, `${patient.firstName} ${patient.lastName}`,
          <Badge tone={assignments.length ? 'success' : 'neutral'}>{assignments.length ? assignments.map(item => item.label).join(' · ') : 'Sans affectation'}</Badge>,
          <div className={styles.actions}><Button variant="secondary" onClick={() => setDetail(patient)}>Consulter</Button>
            <RowActions label={`Actions pour ${patient.id}`}><Button variant="secondary" onClick={() => setEditor(patient)}>Modifier</Button>
            <a href={`#/assignments?patient=${encodeURIComponent(patient.id)}`}>Affectations</a></RowActions>
          </div>] }))} />
    </Card>
    {editor && <PatientEditor patient={editor} close={() => setEditor(undefined)} pending={pending}
      error={<Notice value={notice?.error ? notice : undefined} />}
      submit={input => void run(async () => { await service.save(input, editor === 'new' ? undefined : editor.id) }, 'Dossier enregistré.', () => setEditor(undefined))} />}
    {detail && <Modal title={`Dossier ${detail.id}`} close={() => setDetail(undefined)}>
      <dl><dt>Patient</dt><dd>{detail.firstName} {detail.lastName}</dd>
        <dt>Date de naissance</dt><dd>{new Intl.DateTimeFormat('fr-FR', { dateStyle: 'long', timeZone: 'UTC' }).format(new Date(detail.birthDate))}</dd>
        <dt>Sexe</dt><dd>{detail.sex}</dd><dt>Informations administratives</dt><dd>{detail.information || 'Aucune information complémentaire'}</dd></dl>
    </Modal>}
  </>
}

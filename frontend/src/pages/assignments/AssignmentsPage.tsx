import { SearchableSelect } from '../../components/ui/SearchableSelect'
import { RowActions } from '../../components/ui/RowActions'
import { useState } from 'react'
import type { PatientService } from '../../api/patients'
import { Button } from '../../components/ui/Button'
import { Card } from '../../components/ui/Card'
import { DataTable, Field, Modal, Notice, PageTitle } from '../../components/ui/Workspace'
import styles from '../../components/ui/Workspace.module.css'
import { useAction } from '../../hooks/useAction'
import type { Assignment, AssignmentKind } from '../../types/patients'
import { displayDate } from '../../utils/format'

export const assignmentLabels: Record<AssignmentKind, string> = { doctor: 'Médecin', service: 'Service' }

export function AssignmentsPage({ service, patientId, refresh }: { service: PatientService; patientId: string; refresh: () => void | Promise<void> }) {
  const [kind, setKind] = useState<AssignmentKind>('doctor')
  const [edit, setEdit] = useState<Assignment>()
  const [targetId, setTargetId] = useState('')
  const [remove, setRemove] = useState<Assignment>()
  const { notice, pending, run } = useAction(refresh)
  const patients = service.list()
  const selected = patientId ? patients.find(item => item.id === patientId) : patients[0]
  const history = selected ? service.assignments(selected.id) : []
  return <>
    <PageTitle title="Affectations" description="Gérez les médecins et services affectés à chaque dossier accessible." />
    <Notice value={remove ? undefined : notice} />
    <Card className={styles.stack}>
      <SearchableSelect label="Dossier patient" value={selected?.id ?? ''} options={patients.map(item => ({
        id: item.id, label: `${item.firstName} ${item.lastName} · ${item.id.slice(0, 8)}`,
      }))} onChange={value => { window.location.hash = `/assignments?patient=${encodeURIComponent(value)}` }} />
      {!selected && <p>{patientId ? 'Dossier indisponible pour ce rôle.' : 'Aucun dossier accessible.'}</p>}
      {selected && <>
        <h2>{edit ? `Remplacer ${edit.label}` : 'Ajouter une affectation'}</h2>
        <form key={edit?.id ?? 'new'} className={styles.row} onSubmit={event => {
          event.preventDefault()
          void run(() => service.assign(selected.id, kind, targetId, edit?.id), 'Affectation enregistrée.', () => {
            setTargetId('')
            setEdit(undefined)
          })
        }}>
          <Field label="Type"><select disabled={!!edit} value={kind} onChange={event => { setKind(event.target.value as AssignmentKind); setTargetId('') }}>
            <option value="doctor">Médecin</option><option value="service">Service</option>
          </select></Field>
          <SearchableSelect key={kind} label={assignmentLabels[kind]} name="target" value={targetId} onChange={setTargetId} required
            options={service.targets(kind).filter(target => !history.some(item => item.kind === kind && item.targetId === target.id && !item.end))
              .map(target => ({ ...target, label: kind === 'doctor' ? `${target.label} · ${target.id.slice(0, 8)}` : target.label }))} />
          <Button type="submit" disabled={pending}>{edit ? 'Enregistrer le remplacement' : 'Affecter'}</Button>
          {edit && <Button variant="secondary" onClick={() => setEdit(undefined)}>Annuler le remplacement</Button>}
        </form>
      </>}
    </Card>
    {selected && <>
      <Card><h2>Affectations actives</h2>
        <DataTable label="Affectations actives" columns={['Type', 'Affectation', 'Début', 'Actions']} rows={history.filter(item => !item.end).map(item => ({
          id: item.id, cells: [assignmentLabels[item.kind], item.label, displayDate(item.start),
            <RowActions label={`Actions pour ${item.label}`}>
              <Button variant="secondary" onClick={() => { setKind(item.kind); setTargetId(''); setEdit(item) }}>Remplacer</Button>
              <Button variant="secondary" onClick={() => setRemove(item)}>Retirer</Button>
            </RowActions>],
        }))} />
      </Card>
      <Card><h2>Historique des affectations</h2>
        <DataTable label="Historique des affectations" columns={['Type', 'Affectation', 'Début', 'Fin']} rows={history.filter(item => item.end).map(item => ({
          id: item.id, cells: [assignmentLabels[item.kind], item.label, displayDate(item.start), item.end && displayDate(item.end)],
        }))} />
      </Card>
    </>}
    {selected && remove && <Modal title="Retirer l’affectation" close={() => setRemove(undefined)}>
      <p>Confirmer la fin de l’affectation à {remove.label} ?</p><Notice value={notice?.error ? notice : undefined} />
      <Button disabled={pending} onClick={() => void run(() => service.removeAssignment(selected.id, remove.id), 'Affectation retirée.', () => {
        if (edit?.id === remove.id) setEdit(undefined)
        setRemove(undefined)
      })}>Confirmer le retrait</Button>
    </Modal>}
  </>
}

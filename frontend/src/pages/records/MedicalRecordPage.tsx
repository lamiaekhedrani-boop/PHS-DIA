import { useEffect, useState } from 'react'
import type { RecordService } from '../../api/records'
import { Badge } from '../../components/ui/Badge'
import { Button } from '../../components/ui/Button'
import { Card } from '../../components/ui/Card'
import { DataTable, Field, Modal, Notice, PageTitle } from '../../components/ui/Workspace'
import styles from '../../components/ui/Workspace.module.css'
import { useAction } from '../../hooks/useAction'
import type { EntryKind, MedicalEntry, MedicalRecord } from '../../types/records'
import { displayDate } from '../../utils/format'

const kinds: EntryKind[] = ['Diagnostic', 'Prescription', 'Observation']

export function MedicalRecordPage({ service, patientId, doctorId }: { service: RecordService; patientId: string; doctorId: string }) {
  const [entry, setEntry] = useState<MedicalEntry | 'new'>()
  const [record, setRecord] = useState<MedicalRecord>()
  const [error, setError] = useState('')
  const { run, notice, pending } = useAction(async () => setRecord(await service.read(patientId)))

  useEffect(() => {
    let active = true
    void service.read(patientId).then(result => {
      if (active) setRecord(result)
    }, cause => {
      if (active) setError(cause instanceof Error ? cause.message : 'Le dossier est indisponible.')
    })
    return () => { active = false }
  }, [service, patientId])

  if (error) return <><PageTitle title="Dossier médical indisponible" description={error} /><a href="#/clinical-patients">Revenir à mes patients</a></>
  if (!record) return <p role="status">Chargement du dossier médical…</p>
  const initial = entry === 'new' ? undefined : entry
  return <>
    <PageTitle title={`Dossier médical · ${record.patient.id}`} description={`${record.patient.firstName} ${record.patient.lastName} · Historique des soins`} />
    <Notice value={entry ? undefined : notice} />
    <div className={styles.grid}>
      <Card><h2>Médecins</h2><ul>{record.doctors.map(person => <li key={person}>{person}</li>)}</ul></Card>
      <Card><h2>Services</h2>{record.services.length ? <ul>{record.services.map(item => <li key={item}>{item}</li>)}</ul> : <p>Aucun service enregistré.</p>}</Card>
    </div>
    <Card>
      <div className={styles.row}><h2>Historique médical</h2><Button onClick={() => setEntry('new')}>Ajouter une entrée</Button></div>
      <DataTable label="Historique médical" columns={['Type', 'Contenu', 'Auteur', 'Date', 'Action']} rows={record.entries.map(item => ({
        id: item.id, cells: [<Badge>{item.kind}</Badge>, item.content, item.author,
          <>{displayDate(item.createdAt)}{item.updatedAt && <small> · Modifiée le {displayDate(item.updatedAt)}</small>}</>,
          item.authorId === doctorId && <Button variant="secondary" onClick={() => setEntry(item)}>Modifier</Button>],
      }))} />
    </Card>
    <a href="#/clinical-patients">Revenir à mes patients</a>
    {entry && <Modal title={initial ? 'Modifier l’entrée médicale' : 'Ajouter une entrée médicale'} close={() => setEntry(undefined)}>
      <Notice value={notice?.error ? notice : undefined} />
      <form className={styles.stack} onSubmit={event => {
        event.preventDefault()
        const data = new FormData(event.currentTarget)
        void run(() => service.save(patientId, initial?.kind ?? data.get('kind') as EntryKind, String(data.get('content')), initial?.id),
          'Entrée médicale enregistrée.', () => setEntry(undefined))
      }}>
        {initial ? <p>{initial.kind}</p> : <Field label="Type d’entrée"><select name="kind">{kinds.map(kind => <option key={kind}>{kind}</option>)}</select></Field>}
        <Field label="Contenu synthétique"><textarea name="content" required maxLength={2000} defaultValue={initial?.content} /></Field>
        <Button type="submit" disabled={pending}>Enregistrer l’entrée</Button>
      </form>
    </Modal>}
  </>
}

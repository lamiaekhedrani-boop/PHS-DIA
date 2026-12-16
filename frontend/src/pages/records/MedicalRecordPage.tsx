import { Identifier } from '../../components/ui/Identifier'
import { useEffect, useState } from 'react'
import { ApiError } from '../../api/request'
import type { RecordService } from '../../api/records'
import recordStyles from './MedicalRecordPage.module.css'
import { LoadingState } from '../../components/ui/LoadingState'
import { Badge } from '../../components/ui/Badge'
import { Button } from '../../components/ui/Button'
import { Card } from '../../components/ui/Card'
import { Field, Modal, Notice, PageTitle } from '../../components/ui/Workspace'
import styles from '../../components/ui/Workspace.module.css'
import { useAction } from '../../hooks/useAction'
import type { EntryKind, MedicalEntry, MedicalRecord } from '../../types/records'
import { displayDate } from '../../utils/format'

const kinds: EntryKind[] = ['Diagnostic', 'Prescription', 'Observation']

export function MedicalRecordPage({ service, patientId, doctorId, entryId }: { service: RecordService; patientId: string; doctorId: string; entryId: string }) {
  const [filter, setFilter] = useState('')
  const [entry, setEntry] = useState<MedicalEntry | 'new'>()
  const [record, setRecord] = useState<MedicalRecord>()
  const [error, setError] = useState('')
  const { run, notice, pending } = useAction(async () => setRecord(await service.read(patientId)))

  useEffect(() => {
    let active = true
    void service.read(patientId).then(result => {
      if (active) setRecord(result)
    }, cause => {
      if (active) {
        setRecord(undefined)
        setEntry(undefined)
        setError(cause instanceof Error ? cause.message : 'Le dossier est indisponible.')
      }
    })
    return () => { active = false }
  }, [service, patientId])

  useEffect(() => {
    if (record && entryId) {
      const target = document.getElementById(`entry-${entryId}`)
      target?.scrollIntoView({ block: 'nearest' })
      target?.focus({ preventScroll: true })
    }
  }, [record, entryId])

  if (error) return <><PageTitle title="Dossier médical indisponible" description={error} /><a href="#/clinical-patients">Revenir à mes patients</a></>
  if (!record) return <LoadingState label="Chargement du dossier médical…" />
  const initial = entry === 'new' ? undefined : entry
  const history = record.entries.filter(item => !filter || item.kind === filter)
  return <>
    <PageTitle title={`Dossier médical · ${record.patient.firstName} ${record.patient.lastName}`} description={`Affecté le ${displayDate(record.patient.assignedAt)}`} actions={<Button onClick={() => setEntry('new')}>Ajouter une entrée</Button>} />
    <Identifier value={record.patient.id} />
    <Notice value={entry ? undefined : notice} />
    <div className={styles.grid}>
      <Card className={recordStyles.care}><h2>Médecins</h2><ul>{record.doctors.map(person => <li key={person}>{person}</li>)}</ul></Card>
      <Card className={recordStyles.care}><h2>Services</h2>{record.services.length ? <ul>{record.services.map(item => <li key={item}>{item}</li>)}</ul> : <p>Aucun service enregistré.</p>}</Card>
    </div>
    <Card>
      <h2>Historique médical</h2>
      <Field label="Filtrer le type d’entrée"><select value={filter} onChange={event => setFilter(event.target.value)}>
        <option value="">Tous les types</option>{kinds.map(kind => <option key={kind}>{kind}</option>)}
      </select></Field>
      {history.length ? <ol className={recordStyles.timeline} aria-label="Historique médical">
        {history.sort((a, b) => b.createdAt.localeCompare(a.createdAt)).map(item => (
          <li key={item.id} id={`entry-${item.id}`} tabIndex={item.id === entryId ? -1 : undefined} data-kind={item.kind} data-selected={item.id === entryId}>
            <header><Badge>{item.kind}</Badge><strong>{item.author}</strong>
              <time dateTime={item.createdAt}>{displayDate(item.createdAt)}</time></header>
            <p>{item.content}</p>
            <div className={styles.actions}>
              {item.updatedAt && <small>Modifiée le {displayDate(item.updatedAt)}</small>}
              {item.authorId === doctorId && <Button variant="secondary" onClick={() => setEntry(item)}>Modifier</Button>}
            </div>
          </li>
        ))}
      </ol> : <p>Aucune entrée médicale à afficher.</p>}
    </Card>
    <a href="#/clinical-patients">Revenir à mes patients</a>
    {entry && <Modal title={initial ? 'Modifier l’entrée médicale' : 'Ajouter une entrée médicale'} close={() => setEntry(undefined)}>
      <Notice value={notice?.error ? notice : undefined} />
      <form className={styles.stack} onSubmit={event => {
        event.preventDefault()
        const data = new FormData(event.currentTarget)
        void run(async () => {
          try {
            await service.save(patientId, initial?.kind ?? data.get('kind') as EntryKind, String(data.get('content')), initial?.id)
          } catch (cause) {
            if (cause instanceof ApiError && cause.status === 403) {
              setRecord(undefined)
              setEntry(undefined)
              setError(cause.message)
            }
            throw cause
          }
        },
          'Entrée médicale enregistrée.', () => setEntry(undefined))
      }}>
        {initial ? <p>{initial.kind}</p> : <Field label="Type d’entrée"><select name="kind">{kinds.map(kind => <option key={kind}>{kind}</option>)}</select></Field>}
        <Field label="Contenu de l’entrée médicale"><textarea name="content" required maxLength={2000} defaultValue={initial?.content} /></Field>
        <Button type="submit" disabled={pending}>Enregistrer l’entrée</Button>
      </form>
    </Modal>}
  </>
}

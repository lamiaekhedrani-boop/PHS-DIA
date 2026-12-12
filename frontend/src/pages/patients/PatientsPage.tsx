import { Identifier } from '../../components/ui/Identifier'
import { RowActions } from '../../components/ui/RowActions'
import { SearchField } from '../../components/ui/SearchField'
import { useEffect, useState } from 'react'
import type { PatientService } from '../../api/patients'
import { Badge } from '../../components/ui/Badge'
import { Button } from '../../components/ui/Button'
import { Card } from '../../components/ui/Card'
import { DataTable, Field, Modal, Notice, PageSize, PageTitle } from '../../components/ui/Workspace'
import styles from '../../components/ui/Workspace.module.css'
import { useAction } from '../../hooks/useAction'
import type { Patient } from '../../types/patients'
import { normalizeSearch } from '../../utils/format'
import { PatientEditor } from './PatientEditor'

export function PatientsPage({ service, refresh, create, patientId, personal = false, unassigned = false }: { service: PatientService; refresh: () => void | Promise<void>; create: boolean; patientId: string; personal?: boolean; unassigned?: boolean }) {
  const [editor, setEditor] = useState<Patient | 'new' | undefined>(() => create ? 'new' : undefined)
  const [detail, setDetail] = useState<Patient | undefined>(() => patientId ? service.list().find(item => item.id === patientId) : undefined)
  const [search, setSearch] = useState('')
  const [status, setStatus] = useState(unassigned ? 'no' : '')
  const [page, setPage] = useState(0)
  const [pageSize, setPageSize] = useState(8)
  const [result, setResult] = useState<{ key: string; data?: Awaited<ReturnType<NonNullable<PatientService['search']>>>; error?: string }>()
  const [detailError, setDetailError] = useState('')
  const { notice, pending, run } = useAction(refresh)
  const key = JSON.stringify([search, status, page, pageSize])
  const readPage = service.search
  const readPatient = service.read
  useEffect(() => {
    if (!readPage) return
    let current = true
    const timer = window.setTimeout(() => {
      void readPage(search, status, page * pageSize, pageSize).then(data => {
        if (current) setResult({ key, data })
      }).catch((error: unknown) => {
        if (current) setResult({ key, error: error instanceof Error ? error.message : 'Recherche indisponible.' })
      })
    }, 180)
    return () => { current = false; window.clearTimeout(timer) }
  }, [readPage, search, status, page, key, pageSize])

  useEffect(() => {
    if (!patientId || !readPatient) return
    let current = true
    void readPatient(patientId).then(patient => { if (current) setDetail(patient) })
      .catch((error: unknown) => { if (current) setDetailError(error instanceof Error ? error.message : 'Dossier indisponible.') })
    return () => { current = false }
  }, [readPatient, patientId])

  const visible = result?.key === key ? result : undefined
  const items = readPage ? visible?.data?.items ?? [] : service.list()
    .map(patient => ({ patient, assignments: service.assignments(patient.id).filter(item => !item.end) }))
    .filter(({ patient, assignments }) => (!status || (status === 'yes') === Boolean(assignments.length)) &&
      normalizeSearch(`${patient.id} ${patient.firstName} ${patient.lastName}`).includes(normalizeSearch(search)))
  const total = visible?.data?.total ?? 0

  return <>
    <PageTitle title={personal ? 'Mes dossiers administratifs' : 'Dossiers administratifs'}
      description={personal ? 'Retrouvez les dossiers que vous avez créés et suivez leurs affectations.' : 'Consultez les dossiers administratifs et suivez les affectations de l’établissement.'} actions={<Button onClick={() => setEditor('new')}>Créer un dossier</Button>} />
    <Notice value={editor ? undefined : notice} />
    <Notice value={detailError ? { error: true, message: detailError } : undefined} />
    <Card>
      <div className={styles.filters}>
        <SearchField label="Nom, prénom ou identifiant" value={search} onChange={value => { setSearch(value); setPage(0) }} />
        <Field label="Affectation"><select value={status} onChange={event => { setStatus(event.target.value); setPage(0) }}>
          <option value="">Toutes</option><option value="yes">Affectés</option><option value="no">Sans affectation</option>
        </select></Field>
        {(search || status) && <Button variant="secondary" onClick={() => { setSearch(''); setStatus(''); setPage(0) }}>Réinitialiser</Button>}
      </div>
      {readPage && !visible && <p role="status">Chargement des dossiers…</p>}
      <Notice value={visible?.error ? { error: true, message: visible.error } : undefined} />
      {(!readPage || visible?.data) && <DataTable key={key} label="Dossiers administratifs" serverPaged={Boolean(readPage)} columns={['Patient', 'Affectations', 'Actions']} rows={items
        .map(({ patient, assignments }) => ({ id: patient.id, cells: [<div><strong>{patient.firstName} {patient.lastName}</strong><br /><Identifier value={patient.id} /></div>,
          <Badge tone={assignments.length ? 'success' : 'neutral'}>{assignments.length ? assignments.map(item => item.label).join(' · ') : 'Sans affectation'}</Badge>,
          <div className={styles.actions}><Button variant="secondary" onClick={() => setDetail(patient)}>Consulter</Button>
            <RowActions label={`Actions pour ${patient.id}`}><Button variant="secondary" onClick={() => setEditor(patient)}>Modifier</Button>
            <a href={`#/assignments?patient=${encodeURIComponent(patient.id)}`}>Affectations</a></RowActions>
          </div>] }))} />}
      {readPage && visible?.data && <div className={styles.pagination}>
        <PageSize value={pageSize} change={size => { setPageSize(size); setPage(0) }} />
        <Button variant="secondary" disabled={page === 0} onClick={() => setPage(page - 1)}>Précédent</Button>
        <span aria-live="polite">Page {page + 1} · {total} résultats</span>
        <Button variant="secondary" disabled={(page + 1) * pageSize >= total} onClick={() => setPage(page + 1)}>Suivant</Button>
      </div>}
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

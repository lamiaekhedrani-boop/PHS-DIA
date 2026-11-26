import { useEffect, useId, useRef, useState } from 'react'
import type { ReactNode } from 'react'
import { Button } from './Button'
import { Card } from './Card'
import styles from './Workspace.module.css'

export function PageTitle({ title, description }: { title: string; description: string }) {
  return <header className={styles.hero}><h1>{title}</h1><p>{description}</p></header>
}

export function Metrics({ items }: { items: readonly (readonly [string, number])[] }) {
  return <div className={styles.grid}>{items.map(([label, value]) => <Card key={label} className={styles.metric}><span>{label}</span><strong>{value}</strong></Card>)}</div>
}

export function Field({ label, children }: { label: string; children: ReactNode }) {
  return <label className={styles.field}>{label}{children}</label>
}

export function DataTable({ label, columns, rows }: { label: string; columns: string[]; rows: { id: string; cells: ReactNode[] }[] }) {
  const [page, setPage] = useState(0)
  const length = 8
  const last = Math.max(0, Math.ceil(rows.length / length) - 1)
  const current = Math.min(page, last)
  if (!rows.length) return <p>Aucun résultat.</p>
  return <>
    <div className={styles.scroll} tabIndex={0} role="region" aria-label={label}>
      <table aria-label={label}><thead><tr>{columns.map(column => <th key={column} scope="col">{column}</th>)}</tr></thead>
        <tbody>{rows.slice(current * length, (current + 1) * length).map(row => <tr key={row.id}>
          {row.cells.map((cell, index) => <td key={columns[index]}>{cell}</td>)}
        </tr>)}</tbody>
      </table>
    </div>
    {last > 0 && <div className={styles.pagination}>
      <Button variant="secondary" disabled={current === 0} onClick={() => setPage(current - 1)}>Précédent</Button>
      <span aria-live="polite">Page {current + 1} sur {last + 1} · {rows.length} résultats</span>
      <Button variant="secondary" disabled={current === last} onClick={() => setPage(current + 1)}>Suivant</Button>
    </div>}
  </>
}

export function Modal({ title, close, children }: { title: string; close: () => void; children: ReactNode }) {
  const ref = useRef<HTMLDialogElement>(null)
  const titleId = useId()
  useEffect(() => {
    const panel = ref.current
    panel?.showModal()
    return () => panel?.close()
  }, [])
  return <dialog ref={ref} className={styles.dialog} aria-labelledby={titleId} onCancel={event => { event.preventDefault(); close() }}>
    <div className={styles.stack}><h2 id={titleId}>{title}</h2>{children}<Button variant="secondary" onClick={close}>Fermer</Button></div>
  </dialog>
}

export function Notice({ value }: { value: { message: string; error: boolean } | undefined }) {
  return value && <p role={value.error ? 'alert' : 'status'} className={`${styles.notice} ${value.error ? styles.error : ''}`}>{value.message}</p>
}

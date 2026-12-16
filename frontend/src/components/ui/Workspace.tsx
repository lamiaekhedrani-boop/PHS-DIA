import { useEffect, useId, useRef, useState } from 'react'
import type { ReactNode } from 'react'
import { Button } from './Button'
import { Icon } from './Icon'
import type { IconName } from './Icon'
import { Card } from './Card'
import styles from './Workspace.module.css'

export function PageTitle({ title, description, actions }: { title: string; description?: string; actions?: ReactNode }) {
  return <header className={styles.hero}><div><h1>{title}</h1>{description && <p>{description}</p>}</div>{actions && <div className={styles.titleActions}>{actions}</div>}</header>
}

export function Metrics({ items }: { items: readonly (readonly [string, number | string, IconName?])[] }) {
  return <div className={styles.grid}>{items.map(([label, value, icon]) => <Card key={label} className={styles.metric}><div><span>{label}</span><strong>{value}</strong></div>{icon && <span className={styles.metricIcon}><Icon name={icon} /></span>}</Card>)}</div>
}

export function Field({ label, children }: { label: string; children: ReactNode }) {
  return <label className={styles.field}>{label}{children}</label>
}

export function PageSize({ value, change }: { value: number; change: (size: number) => void }) {
  return <Field label="Lignes par page"><select value={value} onChange={event => change(Number(event.target.value))}>
    {[8, 16, 32].map(size => <option key={size}>{size}</option>)}
  </select></Field>
}

export function DataTable({ label, columns, rows, serverPaged = false }: {
  label: string; columns: string[]; rows: { id: string; cells: ReactNode[] }[]; serverPaged?: boolean
}) {
  const [page, setPage] = useState(0)
  const [length, setLength] = useState(8)
  const last = Math.max(0, Math.ceil(rows.length / length) - 1)
  const current = Math.min(page, last)
  if (!rows.length) return <p className={styles.empty}><Icon name="file" size={17} />Aucun résultat.</p>
  return <>
    <div className={styles.scroll} tabIndex={0} role="region" aria-label={label}>
      <table aria-label={label}><thead><tr>{columns.map(column => <th key={column} scope="col">{column}</th>)}</tr></thead>
        <tbody>{(serverPaged ? rows : rows.slice(current * length, (current + 1) * length)).map(row => <tr key={row.id}>
          {row.cells.map((cell, index) => <td key={columns[index]}>{cell}</td>)}
        </tr>)}</tbody>
      </table>
    </div>
    {!serverPaged && rows.length > 8 && <div className={styles.pagination}>
      <PageSize value={length} change={size => { setLength(size); setPage(0) }} />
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
    const opener = document.activeElement
    panel?.showModal()
    return () => {
      panel?.close()
      if (opener instanceof HTMLElement && opener.isConnected) opener.focus({ preventScroll: true })
    }
  }, [])
  return <dialog ref={ref} className={styles.dialog} aria-labelledby={titleId} onCancel={event => { event.preventDefault(); close() }}>
    <div className={styles.stack}><h2 id={titleId}>{title}</h2>{children}<Button className={styles.dialogClose} variant="secondary" onClick={close}>Fermer</Button></div>
  </dialog>
}

export function Notice({ value }: { value: { message: string; error: boolean } | undefined }) {
  return value && <p role={value.error ? 'alert' : 'status'} className={`${styles.notice} ${value.error ? styles.error : ''}`}>{value.message}</p>
}

import type { ReactNode } from 'react'
import styles from './Workspace.module.css'

export function RowActions({ label, children }: { label: string; children: ReactNode }) {
  return <details className={styles.context} onKeyDown={event => {
    if (event.key === 'Escape' && event.currentTarget.open) {
      event.stopPropagation()
      event.currentTarget.open = false
      event.currentTarget.querySelector('summary')?.focus()
    }
  }}><summary aria-label={label}>Actions</summary><div>{children}</div></details>
}

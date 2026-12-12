import { useId, useRef } from 'react'
import type { ReactNode } from 'react'
import { Button } from './Button'
import styles from './Workspace.module.css'

export function RowActions({ label, children }: { label: string; children: ReactNode }) {
  const id = useId()
  const panel = useRef<HTMLDivElement>(null)
  return <div className={styles.context}>
    <Button variant="secondary" popoverTarget={id} aria-label={label}>Actions</Button>
    <div id={id} popover="auto" ref={panel} className={styles.contextPanel} aria-label={label} role="group"
      onClick={event => {
        if (event.target instanceof Element && event.target.closest('button, a[href]')) panel.current?.hidePopover()
      }}>
      {children}
    </div>
  </div>
}

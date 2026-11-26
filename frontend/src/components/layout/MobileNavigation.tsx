import { useId, useRef, useState } from 'react'
import type { KeyboardEvent } from 'react'
import { IconButton } from '../ui/IconButton'
import { Sidebar } from './Sidebar'
import type { NavigationItem } from './Sidebar'
import styles from './MobileNavigation.module.css'

export function MobileNavigation({ items, current }: { items: readonly NavigationItem[]; current?: string | undefined }) {
  const dialog = useRef<HTMLDialogElement>(null)
  const trigger = useRef<HTMLButtonElement>(null)
  const closeButton = useRef<HTMLButtonElement>(null)
  const destination = useRef<string | null>(null)
  const [isOpen, setIsOpen] = useState(false)
  const dialogId = useId()
  const titleId = useId()

  function openDialog() {
    const panel = dialog.current
    if (!panel || panel.open) return
    panel.showModal()
    closeButton.current?.focus()
    setIsOpen(true)
  }

  function restoreFocus() {
    setIsOpen(false)
    const href = destination.current
    destination.current = null
    const target = href?.startsWith('#') ? document.getElementById(href.startsWith('#/') ? 'contenu' : href.slice(1)) : null
    if (target) target.focus({ preventScroll: true })
    else trigger.current?.focus()
  }

  function keepFocus(event: KeyboardEvent<HTMLDialogElement>) {
    if (event.key !== 'Tab') return
    const first = closeButton.current
    const links = event.currentTarget.querySelectorAll<HTMLAnchorElement>('a[href]')
    const last = links[links.length - 1] ?? first
    if (event.shiftKey && document.activeElement === first) {
      event.preventDefault()
      last?.focus()
    } else if (!event.shiftKey && document.activeElement === last) {
      event.preventDefault()
      first?.focus()
    }
  }

  return (
    <div className={styles.mobile}>
      <IconButton
        ref={trigger}
        label="Ouvrir le menu"
        icon="☰"
        aria-haspopup="dialog"
        aria-controls={dialogId}
        aria-expanded={isOpen}
        onClick={openDialog}
      />
      <dialog ref={dialog} id={dialogId} aria-labelledby={titleId} onClose={restoreFocus} onKeyDown={keepFocus} className={styles.dialog}>
        <div className={styles.heading}>
          <h2 id={titleId}>Menu</h2>
          <IconButton ref={closeButton} label="Fermer le menu" icon="×" onClick={() => dialog.current?.close()} />
        </div>
        <Sidebar items={items} current={current} onNavigate={(href) => {
          destination.current = href
          dialog.current?.close()
        }} />
      </dialog>
    </div>
  )
}

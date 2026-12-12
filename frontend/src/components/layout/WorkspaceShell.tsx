import { useId, useRef, useState } from 'react'
import type { ReactNode } from 'react'
import { Icon } from '../ui/Icon'
import type { IconName } from '../ui/Icon'
import styles from './WorkspaceShell.module.css'

type Link = { href: string; label: string; icon: IconName }
type Props = { account: { name: string; initials: string; role: string }; navigation: readonly Link[]; current: string; children: ReactNode; demo?: boolean; logout?: () => void }

function NavigationLinks({ links, current, onFollow }: { links: readonly Link[]; current: string; onFollow?: () => void }) {
  return <nav aria-label="Espace métier">{links.map(link =>
    <a key={link.href} href={link.href} aria-current={current === link.href ? 'page' : undefined} onClick={onFollow}>
      <Icon name={link.icon} /><span>{link.label}</span>
    </a>)}</nav>
}

export function WorkspaceShell({ account, navigation, current, children, demo = true, logout }: Props) {
  const dialog = useRef<HTMLDialogElement>(null)
  const menu = useRef<HTMLDetailsElement>(null)
  const main = useRef<HTMLElement>(null)
  const opener = useRef<HTMLButtonElement>(null)
  const followed = useRef(false)
  const [open, setOpen] = useState(false)
  const drawerId = useId()
  const sidebarId = useId()
  const [collapsed, setCollapsed] = useState(false)
  const pageLabel = navigation.find(link => link.href === current)?.label ??
    ({ '#/records': 'Dossier médical', '#/profile': 'Mon compte', '#/settings': 'Préférences' } as Record<string, string>)[current]

  function openDrawer(button: HTMLButtonElement) {
    opener.current = button
    followed.current = false
    if (menu.current) menu.current.open = false
    dialog.current?.showModal()
    setOpen(true)
  }

  return <div className={styles.shell} data-collapsed={collapsed}>
    <a className={styles.skip} href="#contenu" onClick={event => { event.preventDefault(); main.current?.focus(); main.current?.scrollIntoView() }}>Aller au contenu principal</a>
    <header className={styles.topbar}>
      <div className={styles.identity}>
        <button type="button" className={styles.desktopToggle} aria-label={collapsed ? "Déployer la barre latérale" : "Rétracter la barre latérale"} aria-expanded={!collapsed} aria-controls={sidebarId} onClick={() => setCollapsed(value => !value)}><Icon name="menu" /></button>
        <button type="button" className={`${styles.iconButton} ${styles.mobileToggle}`} aria-label="Ouvrir la navigation" aria-haspopup="dialog" aria-expanded={open} aria-controls={drawerId} onClick={event => openDrawer(event.currentTarget)}><Icon name="menu" /></button>
        <button type="button" className={`${styles.brand} ${styles.mobileToggle}`} aria-label="PHS-DIA, ouvrir la navigation" onClick={event => openDrawer(event.currentTarget)}><span className={styles.mark} aria-hidden="true">+</span> PHS-DIA</button>
        <span className={`${styles.brand} ${styles.desktopBrand}`}><span className={styles.mark} aria-hidden="true">+</span>PHS-DIA</span>
      </div>
      <div className={styles.identity}>
        {demo && <span className={styles.demo}>Démo <span>locale</span></span>}
        <details ref={menu} className={styles.profile} onBlur={event => {
          if (!event.currentTarget.contains(event.relatedTarget)) event.currentTarget.open = false
        }} onKeyDown={event => {
          if (event.key === 'Escape' && event.currentTarget.open) {
            event.currentTarget.open = false
            event.currentTarget.querySelector('summary')?.focus()
          }
        }}>
          <summary aria-label={`Menu du profil, ${account.name}, ${account.role}`}><span className={styles.avatar}>{account.initials}</span><span className={styles.profileName}><strong>{account.name}</strong><small>{account.role}</small></span><Icon name="chevron" size={16} /></summary>
          <div className={styles.profileLinks}>
            <div className={styles.profileAccount}><strong>{account.name}</strong><small>{account.role}</small></div>
            <a href="#/profile" onClick={() => { if (menu.current) menu.current.open = false }}>{demo ? "Mon profil" : "Mon compte"}</a>
            <a href="#/settings" onClick={() => { if (menu.current) menu.current.open = false }}>{demo ? "Paramètres" : "Préférences"}</a>
            <a href="#/logout" onClick={event => {
              if (menu.current) menu.current.open = false
              if (logout) {
                event.preventDefault()
                logout()
              }
            }}>Déconnexion</a>
          </div>
        </details>
      </div>
    </header>
    <dialog id={drawerId} ref={dialog} aria-label="Navigation principale" className={styles.drawer} onClose={() => {
      setOpen(false)
      if (followed.current) main.current?.focus({ preventScroll: true })
      else opener.current?.focus({ preventScroll: true })
    }} onKeyDown={event => {
      if (event.key !== 'Tab') return
      const items = event.currentTarget.querySelectorAll<HTMLElement>('button, a[href]')
      const first = items[0]
      const last = items[items.length - 1]
      if (event.shiftKey && document.activeElement === first) {
        event.preventDefault()
        last?.focus()
      } else if (!event.shiftKey && document.activeElement === last) {
        event.preventDefault()
        first?.focus()
      }
    }} onClick={event => {
      if (event.target === event.currentTarget) {
        const bounds = event.currentTarget.getBoundingClientRect()
        if (event.clientX < bounds.left || event.clientX > bounds.right || event.clientY < bounds.top || event.clientY > bounds.bottom) dialog.current?.close()
      }
    }}>
      <div className={styles.drawerHeading}><span className={styles.brand}><span className={styles.mark} aria-hidden="true">+</span> PHS-DIA</span>
        <button className={styles.iconButton} type="button" aria-label="Fermer la navigation" onClick={() => dialog.current?.close()}><Icon name="close" /></button>
      </div>
      <p className={styles.drawerRole}>{account.role}</p>
      <NavigationLinks links={navigation} current={current} onFollow={() => { followed.current = true; dialog.current?.close() }} />
    </dialog>
    <div className={styles.body}>
      <aside id={sidebarId} className={styles.sidebar}>
        <p className={styles.drawerRole}>{account.role}</p>
        <NavigationLinks links={navigation} current={current} />
      </aside>
      <main id="contenu" ref={main} tabIndex={-1} className={styles.main}>
        {pageLabel && current !== '#/dashboard' && <nav className={styles.breadcrumb} aria-label="Fil d’Ariane">
          <a href="#/dashboard">Accueil</a><span aria-hidden="true">/</span><span aria-current="page">{pageLabel}</span>
        </nav>}
        {children}
      </main>
    </div>
  </div>
}

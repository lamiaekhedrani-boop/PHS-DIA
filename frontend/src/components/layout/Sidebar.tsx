import styles from './Sidebar.module.css'

export type NavigationItem = { href: string; label: string; icon?: string }

type SidebarProps = {
  items: readonly NavigationItem[]
  current?: string | undefined
  onNavigate?: (href: string) => void
}

export function Sidebar({ items, current, onNavigate }: SidebarProps) {
  return (
    <nav aria-label="Navigation principale" className={styles.navigation}>
      <ul>
        {items.map(({ href, label, icon }) => (
          <li key={href}>
            <a aria-current={href === current ? 'page' : undefined} href={href} onClick={() => onNavigate?.(href)}>
              {icon && <span aria-hidden="true">{icon}</span>}
              {label}
            </a>
          </li>
        ))}
      </ul>
    </nav>
  )
}

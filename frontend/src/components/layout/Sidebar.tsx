import styles from './Sidebar.module.css'

export type NavigationItem = { href: string; label: string; icon?: string }

type SidebarProps = {
  items: readonly NavigationItem[]
  onNavigate?: (href: string) => void
}

export function Sidebar({ items, onNavigate }: SidebarProps) {
  return (
    <nav aria-label="Navigation principale" className={styles.navigation}>
      <ul>
        {items.map(({ href, label, icon }) => (
          <li key={href}>
            <a href={href} onClick={() => onNavigate?.(href)}>
              {icon && <span aria-hidden="true">{icon}</span>}
              {label}
            </a>
          </li>
        ))}
      </ul>
    </nav>
  )
}

import type { ReactNode } from 'react'
import styles from './Topbar.module.css'

type TopbarProps = { menu: ReactNode; actions: ReactNode }

export function Topbar({ menu, actions }: TopbarProps) {
  return (
    <header className={styles.bar}>
      <div className={styles.identity}>
        {menu}
        <span className={styles.mark} aria-hidden="true">+</span>
        <div className={styles.brand}>
          <span>PHS-DIA</span>
          <span className={styles.subtitle}>Plateforme hospitalière</span>
        </div>
      </div>
      {actions}
    </header>
  )
}

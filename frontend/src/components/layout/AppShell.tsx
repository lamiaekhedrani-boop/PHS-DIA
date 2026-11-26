import type { ReactNode } from 'react'
import { MobileNavigation } from './MobileNavigation'
import { Sidebar } from './Sidebar'
import type { NavigationItem } from './Sidebar'
import { Topbar } from './Topbar'
import styles from './AppShell.module.css'

type AppShellProps = { children: ReactNode; navigation: readonly NavigationItem[]; actions: ReactNode; current?: string | undefined }

export function AppShell({ children, navigation, actions, current }: AppShellProps) {
  return (
    <div className={styles.shell}>
      <a href="#contenu" className={styles.skip}>Aller au contenu principal</a>
      <Topbar menu={<MobileNavigation items={navigation} current={current} />} actions={actions} />
      <aside className={styles.sidebar}><Sidebar items={navigation} current={current} /></aside>
      <main id="contenu" tabIndex={-1} className={styles.main}>
        <div className={styles.content}>{children}</div>
      </main>
    </div>
  )
}

import type { ReactNode } from 'react'
import styles from './Badge.module.css'

type BadgeProps = { children: ReactNode; tone?: 'neutral' | 'success' }

export function Badge({ children, tone = 'neutral' }: BadgeProps) {
  return <span className={styles[tone]}>{children}</span>
}

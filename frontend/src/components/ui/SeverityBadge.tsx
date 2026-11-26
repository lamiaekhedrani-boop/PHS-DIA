import type { Alert } from '../../types/security'
import styles from './Workspace.module.css'

const tones = { Haute: styles.high, Moyenne: styles.medium, Faible: styles.low }

export function SeverityBadge({ severity }: { severity: Alert['severity'] }) {
  return <span className={`${styles.severity} ${tones[severity]}`}>{severity}</span>
}

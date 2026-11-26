import { Card } from '../ui/Card'
import styles from './Bars.module.css'

export function Bars({ title, values }: { title: string; values: { label: string; count: number; tone?: string }[] }) {
  const max = Math.max(1, ...values.map(item => item.count))
  return <Card><h2>{title}</h2><ul className={styles.bars}>{values.map(({ label, count, tone }) =>
    <li key={label}><span>{label}</span><div aria-hidden="true" className={styles.track}>
      <span className={tone === 'échecs' ? styles.failures : undefined} style={{ width: `${count / max * 100}%` }} />
    </div><strong>{count}</strong></li>,
  )}</ul></Card>
}

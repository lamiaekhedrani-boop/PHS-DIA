import { useId } from 'react'
import styles from './ActivityCharts.module.css'

export type Series = { label: string; values: number[] }

export function ActivityChart({ labels, series }: { labels: string[]; series: Series[] }) {
  const id = useId()
  const width = 560
  const height = 160
  const max = Math.max(4, Math.ceil(Math.max(0, ...series.flatMap(item => item.values)) / 4) * 4)
  const x = (index: number) => 28 + index * (width - 43) / Math.max(1, labels.length - 1)
  const y = (value: number) => 10 + (1 - value / max) * (height - 24)
  return <div className={styles.chart}>
    <svg className={styles.plot} viewBox={`0 0 ${width} ${height}`} role="img" aria-labelledby={id}>
      <title id={id}>Courbes d’activité. Les valeurs détaillées sont disponibles sous le graphique.</title>
      {[0, 1, 2, 3, 4].map(tick => {
        const value = max * tick / 4
        return <g key={tick}><text x={0} y={y(value) + 4}>{value}</text><line x1={x(0)} x2={width - 15} y1={y(value)} y2={y(value)} /></g>
      })}
      {series.map(({ label, values }, index) => <g key={label} className={index ? styles.secondary : styles.primary}>
        <polyline points={values.map((value, point) => `${x(point)},${y(value)}`).join(' ')} fill="none" stroke="currentColor" strokeWidth={2.75} strokeDasharray={index ? "6 4" : undefined} strokeLinejoin="round" strokeLinecap="round" />
        {values.map((value, point) => <circle key={point} cx={x(point)} cy={y(value)} r={3.25} fill="currentColor" />)}
      </g>)}
    </svg>
    <div className={styles.axis} aria-hidden="true">{labels.map(label => <span key={label}>{label}</span>)}</div>
    <ul className={styles.legend}>{series.map(({ label }, index) => <li key={label}><span className={index ? styles.secondary : styles.primary} />{label}</li>)}</ul>
    <details className={styles.values}><summary>Valeurs par jour</summary><table><thead><tr><th scope="col">Jour</th>
      {series.map(({ label }) => <th key={label} scope="col">{label}</th>)}</tr></thead>
      <tbody>{labels.map((label, index) => <tr key={label}><th scope="row">{label}</th>{series.map(item => <td key={item.label}>{item.values[index] ?? 0}</td>)}</tr>)}</tbody>
    </table></details>
  </div>
}

type Segment = { label: string; count: number; tone?: 'danger' | 'warning' | 'neutral' }

export function DonutChart({ items }: { items: Segment[] }) {
  const total = items.reduce((sum, item) => sum + item.count, 0)
  const ring = items.reduce<{ segments: { item: Segment; start: number; size: number }[]; position: number }>((result, item) => {
    const size = total ? 100 * item.count / total : 0
    return { segments: [...result.segments, { item, start: result.position, size }], position: result.position + size }
  }, { segments: [], position: 0 })
  return <div className={styles.donut}>
    <svg viewBox="0 0 120 120" aria-hidden="true">
      <circle className={styles.track} cx={60} cy={60} r={47} fill="none" strokeWidth={13} />
      {ring.segments.filter(segment => segment.size > 0).map(({ item, start, size }) =>
        <circle key={item.label} className={styles[item.tone ?? 'neutral']} cx={60} cy={60} r={47} pathLength={100}
          fill="none" stroke="currentColor" strokeWidth={13} strokeDasharray={`${size} ${100 - size}`} strokeDashoffset={-start} transform="rotate(-90 60 60)" />)}
      <text className={styles.total} x={60} y={67} textAnchor="middle">{total}</text>
    </svg>
    <ul className={styles.donutLegend}>{items.map(item => <li key={item.label}><span className={styles[item.tone ?? 'neutral']} />{item.label}<strong>{item.count}</strong></li>)}</ul>
  </div>
}

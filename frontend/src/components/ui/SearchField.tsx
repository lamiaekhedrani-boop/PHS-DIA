import { Icon } from './Icon'
import { Field } from './Workspace'
import styles from './Workspace.module.css'

export function SearchField({ label, value, onChange }: { label: string; value: string; onChange: (value: string) => void }) {
  return <Field label={label}><span className={styles.search}><Icon name="search" size={17} />
    <input type="search" value={value} onChange={event => onChange(event.currentTarget.value)} />
  </span></Field>
}

import { useState } from 'react'
import { normalizeSearch } from '../../utils/format'
import { Field } from './Workspace'
import { SearchField } from './SearchField'
import styles from './Workspace.module.css'

type Option = { id: string; label: string }
export function SearchableSelect({ label, options, name, value, onChange, required }: {
  label: string; options: readonly Option[]; name?: string; value: string;
  onChange: (value: string) => void; required?: boolean
}) {
  const [search, setSearch] = useState('')
  const visible = options.filter(option => option.id === value ||
    normalizeSearch(`${option.label} ${option.id}`).includes(normalizeSearch(search)))
  return <div className={styles.selectGroup}>
    <SearchField label={`Rechercher · ${label}`} value={search} onChange={setSearch} />
    <Field label={label}><select name={name} value={value} onChange={event => onChange(event.target.value)} required={required ?? false}>
      <option value="">{visible.length ? 'Choisir' : 'Aucun résultat'}</option>
      {visible.map(option => <option value={option.id} key={option.id}>{option.label}</option>)}
    </select></Field>
  </div>
}

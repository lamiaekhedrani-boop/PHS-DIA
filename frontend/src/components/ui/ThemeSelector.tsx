import { parseTheme } from '../../app/theme/preference'
import type { ThemePreference } from '../../app/theme/preference'
import styles from './ThemeSelector.module.css'

type ThemeSelectorProps = {
  value: ThemePreference
  onChange: (value: ThemePreference) => void
}

export function ThemeSelector({ value, onChange }: ThemeSelectorProps) {
  return (
    <label className={styles.label}>
      Thème
      <select value={value} onChange={(event) => onChange(parseTheme(event.currentTarget.value))}>
        <option value="system">Système</option>
        <option value="light">Clair</option>
        <option value="dark">Sombre</option>
      </select>
    </label>
  )
}

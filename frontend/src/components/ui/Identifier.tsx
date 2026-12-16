import { useState } from 'react'
import styles from './Workspace.module.css'

export function Identifier({ value }: { value: string }) {
  const [feedback, setFeedback] = useState('')
  const compact = value.length > 19 ? `${value.slice(0, 8)}…${value.slice(-4)}` : value
  async function copy() {
    try {
      await navigator.clipboard.writeText(value)
      setFeedback('Identifiant copié.')
    } catch {
      setFeedback(value)
    }
  }

  return <span className={styles.identifier}>
    <button type="button" title={value} aria-label={`Copier l’identifiant ${value}`} onClick={() => void copy()}>{compact}</button>
    {feedback && <small role="status">{feedback}</small>}
  </span>
}

import styles from './LoadingState.module.css'

export function LoadingState({ label }: { label: string }) {
  return <p role="status" className={styles.state}><span aria-hidden="true" />{label}</p>
}

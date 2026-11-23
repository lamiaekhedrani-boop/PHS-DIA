import styles from './BootstrapPage.module.css'

export function BootstrapPage() {
  return (
    <section className={styles.card} aria-labelledby="bootstrap-title">
      <h1 id="bootstrap-title">PHS-DIA</h1>
      <p>Plateforme hospitalière sécurisée avec détection intelligente des anomalies</p>
      <p className={styles.status}>Interface initialisée</p>
    </section>
  )
}

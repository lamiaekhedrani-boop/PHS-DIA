import { useState } from 'react'
import { Badge } from '../../components/ui/Badge'
import { Button } from '../../components/ui/Button'
import { Card } from '../../components/ui/Card'
import { Input } from '../../components/ui/Input'
import { LoadingState } from '../../components/ui/LoadingState'
import styles from './BootstrapPage.module.css'

export function BootstrapPage() {
  const [showLoading, setShowLoading] = useState(false)

  return (
    <div className={styles.page}>
      <section id="apercu" tabIndex={-1} className={styles.hero} aria-labelledby="bootstrap-title">
        <p className={styles.eyebrow}>Design system Digital Health</p>
        <h1 id="bootstrap-title">PHS-DIA</h1>
        <p className={styles.description}>Plateforme hospitalière sécurisée avec détection intelligente des anomalies</p>
        <div><Badge tone="success">Interface initialisée</Badge></div>
        <div className={styles.motif} aria-hidden="true"><span>+</span></div>
      </section>
      <section id="composants" tabIndex={-1} className={styles.section} aria-labelledby="components-title">
        <h2 id="components-title">Composants d’interface</h2>
        <div className={styles.grid}>
          <Card className={styles.example}>
            <h3 className={styles.cardTitle}><span aria-hidden="true">Aa</span>Saisie</h3>
            <Input label="Libellé d’exemple" placeholder="Saisir un libellé" />
          </Card>
          <Card className={styles.example}>
            <h3 className={styles.cardTitle}><span aria-hidden="true">◷</span>Retour d’état</h3>
            <div>
              <Button aria-pressed={showLoading} onClick={() => setShowLoading(!showLoading)}>
                Aperçu du chargement
              </Button>
            </div>
            <div className={styles.feedback}>
              {showLoading && <LoadingState label="Chargement de démonstration…" />}
            </div>
          </Card>
        </div>
      </section>
    </div>
  )
}

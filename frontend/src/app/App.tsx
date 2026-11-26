import { lazy, Suspense } from 'react'
import { LoadingState } from '../components/ui/LoadingState'
import styles from '../components/ui/Workspace.module.css'

const DemoWorkspace = import.meta.env.DEV && import.meta.hot ? lazy(() => import('./DemoWorkspace')) : undefined

// Le fournisseur OIDC pourra prendre le relais sur cette frontière d’accès.
export function App() {
  if (DemoWorkspace) return <Suspense fallback={<LoadingState label="Chargement de la démonstration" />}><DemoWorkspace /></Suspense>

  return <main id="contenu" tabIndex={-1} className={styles.access}>
    <p>PHS-DIA</p><h1>Accès protégé</h1>
    <p>Connexion indisponible. Le service d’authentification doit être configuré.</p>
  </main>
}

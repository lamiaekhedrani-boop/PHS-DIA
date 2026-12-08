import { lazy, Suspense } from 'react'
import { LoadingState } from '../components/ui/LoadingState'
import styles from '../components/ui/Workspace.module.css'

const ConnectedWorkspace = import.meta.env.VITE_AUTH_ENABLED === 'true' ? lazy(() => import('./ConnectedWorkspace')) : undefined
const DemoWorkspace = !ConnectedWorkspace && import.meta.env.DEV && import.meta.hot ? lazy(() => import('./DemoWorkspace')) : undefined

export function App() {
  if (ConnectedWorkspace) return <Suspense fallback={<LoadingState label="Chargement de l’espace sécurisé" />}><ConnectedWorkspace /></Suspense>
  if (DemoWorkspace) return <Suspense fallback={<LoadingState label="Chargement de la démonstration" />}><DemoWorkspace /></Suspense>

  return <main id="contenu" tabIndex={-1} className={styles.access}>
    <p>PHS-DIA</p><h1>Accès protégé</h1>
    <p>Connexion indisponible. Le service d’authentification doit être configuré.</p>
  </main>
}

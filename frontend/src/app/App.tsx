import { lazy, Suspense, useEffect, useState } from 'react'
import { AppShell } from '../components/layout/AppShell'
import { LoadingState } from '../components/ui/LoadingState'
import { ThemeSelector } from '../components/ui/ThemeSelector'
import { BootstrapPage } from '../pages/bootstrap/BootstrapPage'
import { bootstrapNavigation } from '../routes/bootstrapNavigation'
import { useTheme } from './theme/useTheme'

const DemoWorkspace = import.meta.env.DEV && import.meta.hot ? lazy(() => import('./DemoWorkspace')) : undefined
const initialWorkspace = () => globalThis.location?.hash.startsWith('#/') ?? false

export function App() {
  const { preference, changePreference } = useTheme()
  const [workspace, setWorkspace] = useState(initialWorkspace)
  useEffect(() => {
    const navigate = () => {
      if (window.location.hash !== '#contenu') setWorkspace(initialWorkspace())
    }
    window.addEventListener('hashchange', navigate)
    return () => window.removeEventListener('hashchange', navigate)
  }, [])
  const actions = <ThemeSelector value={preference} onChange={changePreference} />

  if (workspace && DemoWorkspace) return <Suspense fallback={<LoadingState label="Chargement de la démonstration" />}>
    <DemoWorkspace actions={actions} />
  </Suspense>

  if (workspace) return <AppShell navigation={[]} actions={actions}>
    <h1>Accès protégé</h1><p>Connexion indisponible. Le service d’authentification doit être configuré.</p>
  </AppShell>

  return <AppShell navigation={bootstrapNavigation} actions={actions}>
    {DemoWorkspace && <a href="#/dashboard">Ouvrir la démonstration métier</a>}
    <BootstrapPage />
  </AppShell>
}

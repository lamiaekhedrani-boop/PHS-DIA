import { AppShell } from '../components/layout/AppShell'
import { ThemeSelector } from '../components/ui/ThemeSelector'
import { BootstrapPage } from '../pages/bootstrap/BootstrapPage'
import { bootstrapNavigation } from '../routes/bootstrapNavigation'
import { useTheme } from './theme/useTheme'

export function App() {
  const { preference, changePreference } = useTheme()

  return (
    <AppShell navigation={bootstrapNavigation} actions={<ThemeSelector value={preference} onChange={changePreference} />}>
      <BootstrapPage />
    </AppShell>
  )
}

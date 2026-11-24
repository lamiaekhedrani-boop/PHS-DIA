import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { App } from './app/App'
import { initializeTheme } from './app/theme/useTheme'
import './styles/global.css'

const root = document.getElementById('root')

if (!root) {
  throw new Error('Le conteneur de l’application est introuvable.')
}

initializeTheme()

createRoot(root).render(
  <StrictMode>
    <App />
  </StrictMode>,
)

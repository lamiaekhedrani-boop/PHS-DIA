import { useState } from 'react'
import { applyTheme, readTheme, saveTheme } from './preference'
import type { ThemePreference } from './preference'

const getStorage = () => window.localStorage

export function initializeTheme() {
  applyTheme(document.documentElement, readTheme(getStorage))
}

export function useTheme() {
  const [preference, setPreference] = useState(() => readTheme(getStorage))

  function changePreference(value: ThemePreference) {
    applyTheme(document.documentElement, value)
    setPreference(value)
    saveTheme(getStorage, value)
  }

  return { preference, changePreference }
}

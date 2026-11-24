export type ThemePreference = 'light' | 'dark' | 'system'

export const themeStorageKey = 'phs-dia.theme'

export function parseTheme(value: unknown): ThemePreference {
  return value === 'light' || value === 'dark' ? value : 'system'
}

export function readTheme(getStorage: () => Pick<Storage, 'getItem'>): ThemePreference {
  try {
    return parseTheme(getStorage().getItem(themeStorageKey))
  } catch {
    return 'system'
  }
}

export function saveTheme(getStorage: () => Pick<Storage, 'setItem'>, preference: ThemePreference) {
  try {
    getStorage().setItem(themeStorageKey, preference)
  } catch {
    // La préférence reste active pour la session.
  }
}

export function applyTheme(root: HTMLElement, preference: ThemePreference) {
  if (preference === 'system') delete root.dataset.theme
  else root.dataset.theme = preference
}

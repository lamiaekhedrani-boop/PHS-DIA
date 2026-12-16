import { useState } from 'react'

export function useAction(refresh: () => void | Promise<void>) {
  const [notice, setNotice] = useState<{ message: string; error: boolean }>()
  const [pending, setPending] = useState(false)

  async function run(action: () => void | Promise<void>, message: string, onSuccess?: () => void) {
    setPending(true)
    setNotice(undefined)
    try {
      await action()
      await refresh()
      onSuccess?.()
      setNotice({ message, error: false })
    } catch (error) {
      setNotice({ message: error instanceof Error ? error.message : 'Une erreur est survenue.', error: true })
    } finally {
      setPending(false)
    }
  }

  return { notice, pending, run }
}

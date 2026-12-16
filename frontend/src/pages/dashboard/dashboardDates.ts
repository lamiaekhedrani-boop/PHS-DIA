const shortDate = new Intl.DateTimeFormat('fr-FR', { day: 'numeric', month: 'short', timeZone: 'UTC' })

export function lastSevenDays(now = Date.now()) {
  return Array.from({ length: 7 }, (_, index) => {
    const date = new Date(now - (6 - index) * 86_400_000)
    return { key: date.toISOString().slice(0, 10), label: shortDate.format(date) }
  })
}

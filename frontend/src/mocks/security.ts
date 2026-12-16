import type { SecurityService } from '../api/security'
import type { Account, Actor, Alert, Dataset, Event, Model } from '../types/security'
import { roleLabels } from '../auth/roles'

const date = () => new Date().toISOString()
const seedDate = (days: number) => new Date(Date.now() - days * 86_400_000).toISOString()

export function createSecurityStore() {
  const users: Account[] = Object.entries(roleLabels).flatMap(([role], index) =>
    Array.from({ length: role === 'MEDECIN' || role === 'ASSISTANT' ? 2 : 1 }, (_, person) => {
      const username = `demo-${index + 1}-${person + 1}`
      return { id: username, username, email: `${username}@example.invalid`, firstName: 'Profil', lastName: `Démo ${index + 1}.${person + 1}`, role: role as Actor['role'], status: index === 2 && person === 1 ? 'Verrouillé' : 'Actif' }
    }),
  )
  const events: Event[] = Array.from({ length: 45 }, (_, index) => ({
    id: `KC-${index + 1}`, date: seedDate(index % 7), actor: users[index % users.length]?.id ?? 'demo-1-1',
    action: index % 4 === 0 ? 'Échec de connexion' : 'Connexion réussie', target: 'Keycloak',
  })).sort((left, right) => right.date.localeCompare(left.date))
  const alerts: Alert[] = [
    { id: 'ALT-1', eventId: 'KC-1', severity: 'Haute', rule: 'Échecs répétés · règle simulée' },
    { id: 'ALT-2', eventId: 'KC-5', severity: 'Moyenne', rule: 'Horaire inhabituel · modèle simulé' },
    { id: 'ALT-3', eventId: 'KC-9', severity: 'Faible', rule: 'Écart de fréquence · modèle simulé' },
  ]
  const audit: Event[] = [{ id: 'AUD-1', date: seedDate(1), actor: 'demo-2-1', action: 'Création de dossier', target: 'PAT-1' }]
  const datasets: Dataset[] = []
  const models: Model[] = []

  function log(actor: Actor, action: string, target: string) {
    audit.unshift({ id: crypto.randomUUID(), date: date(), actor: actor.id, action, target })
  }

  function forActor(actor: Actor): SecurityService {
    const allowed = () => {
      if (actor.role !== 'ADMIN_SYS') throw new Error('Accès refusé à la sécurité.')
    }
    const read = <T extends object>(items: T[]) => () => {
      allowed()
      return items.map(item => ({ ...item }))
    }
    return {
      accounts: read(users), events: read(events), audit: read(audit), alerts: read(alerts), datasets: read(datasets), models: read(models),
      saveAccount(input, id) {
        allowed()
        if (users.some(user => user.id !== id && (user.username.toLowerCase() === input.username.toLowerCase() || user.email.toLowerCase() === input.email.toLowerCase()))) {
          throw new Error('Cet identifiant ou cette adresse existe déjà.')
        }
        const previous = id ? users.find(user => user.id === id) : undefined
        if (id && !previous) throw new Error('Compte introuvable.')
        const saved = { ...input, id: previous?.id ?? crypto.randomUUID(), status: previous?.status ?? 'Actif' } as const
        if (previous) Object.assign(previous, saved)
        else users.push(saved)
        log(actor, previous ? 'Modification de compte' : 'Création de compte', saved.id)
      },
      setAccountStatus(id, status) {
        allowed()
        const user = users.find(user => user.id === id)
        if (!user) throw new Error('Compte introuvable.')
        user.status = status
        log(actor, status === 'Actif' ? 'Déblocage de compte' : 'Désactivation de compte', id)
      },
      acknowledge(id) {
        allowed()
        const alert = alerts.find(item => item.id === id)
        if (!alert || alert.handledAt) throw new Error('Alerte indisponible.')
        alert.handledAt = date()
        log(actor, 'Acquittement d’alerte', id)
      },
      async importDataset(file) {
        allowed()
        if (!/\.csv$/i.test(file.name) || file.size > 2_000_000) throw new Error('Choisissez un CSV synthétique de 2 Mo maximum.')
        const [header = '', ...rows] = (await file.text()).replace(/^\uFEFF/, '').trim().split(/\r?\n/)
        const columns = header.split(',').map(value => value.trim())
        const label = columns.indexOf('is_anomaly')
        if (label === -1 || columns.length < 2 || columns.some(value => !/^[a-zA-Z_][a-zA-Z_0-9]*$/.test(value)) ||
            new Set(columns).size !== columns.length || rows.length < 2 || rows.some(row => {
              const values = row.split(',').map(value => value.trim())
              return values.length !== columns.length || values.some(value => !value || !Number.isFinite(Number(value))) || !/^[01]$/.test(values[label] ?? '')
            })) throw new Error('Le CSV doit contenir des variables numériques, au moins deux lignes et une colonne is_anomaly (0 ou 1).')
        const id = crypto.randomUUID()
        datasets.unshift({ id, name: file.name, size: file.size, date: date(), actor: actor.id, rows: rows.length })
        log(actor, 'Import de dataset', id)
      },
      train(datasetId) {
        allowed()
        if (!datasets.some(item => item.id === datasetId)) throw new Error('Dataset introuvable.')
        models.unshift({ version: models.length + 1, datasetId, date: date(), train: 0.96, test: 0.91, status: 'Entraîné' })
        log(actor, 'Réentraînement simulé', datasetId)
      },
      decide(version, approve) {
        allowed()
        const model = models.find(item => item.version === version)
        if (model?.status !== 'Entraîné') throw new Error('Cette version ne peut plus être évaluée.')
        if (approve) models.filter(item => item.status === 'Actif').forEach(item => { item.status = 'Archivé' })
        model.status = approve ? 'Actif' : 'Rejeté'
        log(actor, approve ? 'Validation de modèle' : 'Rejet de modèle', `v${version}`)
      },
    }
  }

  return { forActor, log }
}

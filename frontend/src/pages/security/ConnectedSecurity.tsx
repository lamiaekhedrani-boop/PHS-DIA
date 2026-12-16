import type { Account } from '../../types/security'
import { Identifier } from '../../components/ui/Identifier'
import { SeverityBadge } from '../../components/ui/SeverityBadge'
import { Badge } from '../../components/ui/Badge'
import dashboardStyles from '../dashboard/Dashboard.module.css'
import { useEffect, useState } from 'react'
import type { FormEvent, ReactNode } from 'react'
import { request } from '../../api/request'
import { ActivityChart, DonutChart } from '../../components/charts/ActivityCharts'
import { Button } from '../../components/ui/Button'
import { Card } from '../../components/ui/Card'
import { DataTable, Field, Metrics, Modal, Notice, PageSize, PageTitle } from '../../components/ui/Workspace'
import styles from '../../components/ui/Workspace.module.css'
import { displayDate } from '../../utils/format'

type Page<T> = { items: T[]; total: number }
type Entry = { id: string; date: string; actor: string | null; action: string; target: string | null; result?: string; kind?: string; ip?: string }
type Alert = { id: string; date: string; rule: string; severity: 'Haute' | 'Moyenne' | 'Faible'; origin: 'ml' | 'rule'; handledAt: string | null }
type Detail = Alert & { actor: string | null; eventId: string; kind: string; ip: string | null; score: number | null; threshold: number | null; modelVersion: number | null; handledBy: string | null; detectors: { rule: string; origin: Alert['origin'] }[] }
type Summary = { events: number; success: number; failures: number; scored: number; activeAccounts: number; activeUsers: number; recentEvents: { id: string; date: string; kind: string; actor: string | null }[]; pending: number; handled: number; severity: Record<string, number>; days: { day: string; success: number; failures: number }[]; recent: (Alert & { handled_at: string | null })[] }
type Status = { available: boolean; lastSuccessAt: string | null }
type Filter = readonly [name: string, label: string, options?: readonly (readonly [string, string])[]]
const period: Filter[] = [['since', 'Début inclus (UTC)'], ['until', 'Fin exclue (UTC)']]
const eventNames: Record<string, string> = { LOGIN: 'Connexion réussie', LOGIN_ERROR: 'Échec de connexion', LOGOUT: 'Déconnexion',
  patient_cree: 'Création de dossier', patient_modifie: 'Modification administrative', alerte_acquittee: 'Acquittement d’alerte',
  acces_refuse: 'Accès refusé', compte_cree: 'Création de compte', role_modifie: 'Modification de rôle' }
const scoreFormat = new Intl.NumberFormat('fr-FR', { maximumFractionDigits: 4 })

function ActorLabel({ id, accounts }: { id: string | null; accounts: readonly Account[] }) {
  if (!id) return 'Utilisateur inconnu'
  const account = accounts.find(item => item.id === id)
  return account ? <span title={id}>{account.username}</span> : <Identifier value={id} />
}

function useRead<T>(url: string, revision: number) {
  const [result, setResult] = useState<{ url: string; revision: number; data?: T; error?: string }>()
  useEffect(() => {
    if (!url) return
    let current = true
    void request<T>(url).then(data => {
      if (current) setResult({ url, revision, data })
    }).catch((error: unknown) => {
      if (current) setResult({ url, revision, error: error instanceof Error ? error.message : 'Lecture indisponible.' })
    })
    return () => { current = false }
  }, [url, revision])
  return result?.url === url && result.revision === revision ? result : undefined
}

function ReadState({ result }: { result: { error?: string } | undefined }) {
  if (!result) return <p role="status">Chargement…</p>
  return <Notice value={result.error ? { error: true, message: result.error } : undefined} />
}

function query(values: Record<string, string>) {
  const params = new URLSearchParams()
  for (const [key, value] of Object.entries(values)) {
    if (value.trim()) params.set(key, key === 'since' || key === 'until' ? value + 'T00:00:00Z' : value.trim())
  }
  return params.toString()
}

function Filters({ fields, initial, apply, refresh }: { fields: Filter[]; initial: Record<string, string>; apply: (values: Record<string, string>) => void; refresh: () => void }) {
  const [draft, setDraft] = useState(initial)
  function submit(event: FormEvent) {
    event.preventDefault()
    apply(draft)
  }
  return <form className={styles.filters} onSubmit={submit}>
    {fields.map(([name, label, options]) => {
      const value = draft[name] ?? ''
      const change = (value: string) => setDraft(previous => ({ ...previous, [name]: value }))
      return <Field key={name} label={label}>{options
        ? <select value={value} onChange={event => change(event.target.value)}><option value="">Tous</option>
          {options.map(([key, text]) => <option key={key} value={key}>{text}</option>)}</select>
        : <input type={name === 'since' || name === 'until' ? 'date' : 'text'} value={value} maxLength={120} onChange={event => change(event.target.value)} />}</Field>
    })}
    <Button type="submit">Appliquer les filtres</Button>
    <Button type="button" variant="secondary" onClick={() => { setDraft(initial); apply(initial) }}>Réinitialiser</Button>
    <Button type="button" variant="secondary" onClick={refresh}>Actualiser</Button>
  </form>
}

function PagedTable<T>({ endpoint, initial, fields, label, columns, cells, revision = 0 }: {
  endpoint: string; initial: Record<string, string>; fields: Filter[]; label: string;
  columns: string[]; cells: (item: T) => { id: string; cells: ReactNode[] }; revision?: number
}) {
  const [values, setValues] = useState(initial)
  const [page, setPage] = useState(0)
  const [pageSize, setPageSize] = useState(8)
  const [refresh, setRefresh] = useState(0)
  const result = useRead<Page<T>>(`${endpoint}?paged=true&limit=${pageSize}&offset=${page * pageSize}&${query(values)}`, revision + refresh)
  const data = result?.data
  const pages = Math.max(1, Math.ceil((data?.total ?? 0) / pageSize))
  return <Card>
    <Filters fields={fields} initial={initial} apply={next => { setValues(next); setPage(0); setRefresh(n => n + 1) }}
      refresh={() => setRefresh(n => n + 1)} />
    <ReadState result={result} />
    {data && <>
      <DataTable label={label} columns={columns} rows={data.items.map(cells)} serverPaged />
      <div className={styles.pagination}>
        <PageSize value={pageSize} change={size => { setPageSize(size); setPage(0) }} />
        <Button variant="secondary" disabled={page === 0} onClick={() => setPage(page - 1)}>Précédent</Button>
        <span aria-live="polite">Page {page + 1} sur {pages} · {data.total} résultats</span>
        <Button variant="secondary" disabled={page + 1 >= pages} onClick={() => setPage(page + 1)}>Suivant</Button>
      </div>
    </>}
  </Card>
}

export function ConnectedAudit({ authentication, user, accounts = [] }: { authentication: boolean; user: string; accounts?: readonly Account[] }) {
  const title = authentication ? 'Événements Keycloak' : 'Traçabilité métier'
  const fields: Filter[] = [
    ['user', 'Utilisateur'],
    authentication ? ['kind', 'Type', [['LOGIN', 'Connexion réussie'], ['LOGIN_ERROR', 'Échec de connexion'], ['LOGOUT', 'Déconnexion']]] : ['action', 'Action exacte'],
    ['result', 'Résultat', [['Autorisé', 'Autorisé'], ['Refusé', 'Refusé']]], ['ip', 'Adresse IP'], ...period,
  ]
  if (!authentication) fields.push(['target', 'Identifiant de la cible'])
  return <>
    <PageTitle title={title} description="Heures affichées dans le fuseau du navigateur. Les filtres utilisent UTC." />
    <nav className={styles.tabs} aria-label="Sources du journal">
      <a href="#/auth" aria-current={authentication ? 'page' : undefined}>Keycloak</a>
      <a href="#/audit" aria-current={!authentication ? 'page' : undefined}>Application</a>
    </nav>
    <PagedTable<Entry> endpoint={authentication ? '/audit/authentication' : '/audit/business'} initial={{ user }} fields={fields}
      label={title} columns={['Date', 'Utilisateur', 'Action', 'Cible', 'Résultat', 'Adresse IP']}
      cells={item => ({ id: item.id, cells: [displayDate(item.date), <ActorLabel id={item.actor} accounts={accounts} />,
        <span title={item.kind ?? item.action}>{eventNames[item.action] ?? item.action}</span>,
        item.target && item.target !== 'Keycloak' ? <Identifier value={item.target} /> : item.target ?? '—', item.kind === 'LOGIN' || item.result === 'succes' ? 'Autorisé'
          : item.kind === 'LOGIN_ERROR' || item.result === 'refuse' ? 'Refusé' : item.result ?? '—', <span className={styles.noWrap}>{item.ip ?? '—'}</span>] })} />
  </>
}

const origin = { rule: 'Règle', ml: 'Isolation Forest' }
const state = (alert: Alert) => alert.handledAt ? 'Acquittée' : 'À traiter'

function AlertDetail({ id, close, changed, accounts }: { id: string; close: () => void; changed: () => void; accounts: readonly Account[] }) {
  const [revision, setRevision] = useState(0)
  const [busy, setBusy] = useState(false)
  const [notice, setNotice] = useState<{ message: string; error: boolean }>()
  const endpoint = '/alerts/' + encodeURIComponent(id)
  const result = useRead<Detail>(endpoint, revision)
  const detail = result?.data
  async function acknowledge() {
    setBusy(true)
    try {
      await request(endpoint + '/acknowledge', 'PUT')
      setNotice({ message: 'Alerte acquittée.', error: false })
      setRevision(n => n + 1)
      changed()
    } catch (error) {
      setNotice({ message: error instanceof Error ? error.message : 'Échec de l’acquittement.', error: true })
    } finally {
      setBusy(false)
    }
  }
  return <Modal title={`Alerte ${id}`} close={close}>
    <ReadState result={result} />
    {detail && <>
      <div className={styles.actions}><SeverityBadge severity={detail.severity} /><Badge>{state(detail)}</Badge></div>
      <section><h3>Événement</h3><dl className={styles.details}>
        <dt>Date et heure</dt><dd>{displayDate(detail.date)}</dd>
        <dt>Utilisateur</dt><dd>{<ActorLabel id={detail.actor} accounts={accounts} />}</dd>
        <dt>Adresse IP</dt><dd>{detail.ip ?? 'Indisponible'}</dd>
        <dt>Événement associé</dt><dd><span title={detail.kind}>{eventNames[detail.kind] ?? detail.kind}</span> <Identifier value={detail.eventId} /></dd>
      </dl></section>
      <section><h3>Origine de détection</h3>
        <p>{new Set(detail.detectors.map(item => item.origin)).size > 1 ? 'Règle et Isolation Forest' : origin[detail.origin]}</p>
        <ul>{detail.detectors.map(item => <li key={item.rule}>{item.rule}</li>)}</ul>
      </section>
      <section><h3>Analyse ML</h3><dl className={styles.details}>
        <dt>Score</dt><dd>{detail.score == null ? 'Indisponible' : <span title={String(detail.score)}>{scoreFormat.format(detail.score)}</span>}</dd>
        <dt>Seuil</dt><dd>{detail.threshold ?? 'Indisponible'}</dd>
        <dt>Modèle</dt><dd>{detail.modelVersion ?? 'Indisponible'}</dd>
        {detail.score != null && detail.threshold != null && <>
          <dt>Décision ML</dt><dd>{detail.score > detail.threshold ? 'Anomalie signalée' : 'Seuil non dépassé'}</dd>
        </>}
      </dl></section>
      {detail.handledAt && <section><h3>Acquittement</h3><p>{displayDate(detail.handledAt)} · {detail.handledBy ? <ActorLabel id={detail.handledBy} accounts={accounts} /> : 'Auteur indisponible'}</p></section>}
      <p>L’acquittement enregistre la prise en charge de l’alerte.</p>
      {!detail.handledAt && <Button disabled={busy} onClick={() => void acknowledge()}>Acquitter l’alerte</Button>}
    </>}
    <Notice value={notice} />
  </Modal>
}

export function ConnectedAlerts({ initialAlert, accounts = [] }: { initialAlert: string; accounts?: readonly Account[] }) {
  const [selected, setSelected] = useState(initialAlert)
  const [revision, setRevision] = useState(0)
  return <>
    <PageTitle title="Alertes de sécurité" />
    <PagedTable<Alert> endpoint="/alerts" initial={{}} revision={revision} label="Alertes"
      fields={[[ 'severity', 'Sévérité', [['Haute', 'Haute'], ['Moyenne', 'Moyenne'], ['Faible', 'Faible']]],
        ['status', 'Statut', [['pending', 'À traiter'], ['handled', 'Acquittée']]],
        ['origin', 'Origine', [['rule', 'Règle'], ['ml', 'Isolation Forest']]], ['rule', 'Déclencheur exact'], ...period]}
      columns={['Date', 'Sévérité', 'Origine', 'Déclencheur', 'Statut', 'Détail']}
      cells={item => ({ id: item.id, cells: [displayDate(item.date), <SeverityBadge severity={item.severity} />, origin[item.origin], item.rule, <Badge>{state(item)}</Badge>,
        <Button variant="secondary" onClick={() => setSelected(item.id)}>Consulter</Button>] })} />
    {selected && <AlertDetail key={selected} id={selected} accounts={accounts} close={() => setSelected('')} changed={() => setRevision(n => n + 1)} />}
  </>
}

function defaultDates() {
  const date = Date.now()
  const day = 86_400_000
  const iso = (time: number) => new Date(time).toISOString().slice(0, 10)
  return { since: iso(date - 6 * day), until: iso(date + day) }
}

export function ConnectedDashboard() {
  const [values, setValues] = useState<Record<string, string>>(defaultDates)
  const [revision, setRevision] = useState(0)
  const refresh = () => setRevision(n => n + 1)
  const result = useRead<Summary>('/audit/summary?' + query(values), revision)
  const collection = useRead<Status>('/audit/collection-status', revision)
  const models = useRead<{ status: string; version: number }[]>('/ml/models', revision)
  const summary = result?.data
  const active = models?.data?.find(model => model.status === 'Actif')
  return <>
    <PageTitle title="Supervision de la sécurité" />
    <Card>
      <h2>État du système</h2>
      <p role="status">{collection?.data?.available ? 'Collecte Keycloak disponible.' : collection ? 'Collecte Keycloak indisponible.' : 'Vérification de la collecte Keycloak…'}
        {' '}{collection?.data?.lastSuccessAt ? `Dernière collecte réussie : ${displayDate(collection.data.lastSuccessAt)}.` : 'Dernière collecte réussie inconnue.'}</p>
      <p>{active ? `Modèle actif : Isolation Forest v${active.version}.` : models?.data ? 'Aucun modèle actif. Les règles déterministes restent disponibles.' : 'État du modèle indisponible.'}</p>
      {summary && <p>Comptes actifs actuellement · {summary.activeAccounts}</p>}
      <Button variant="secondary" onClick={refresh}>Actualiser le statut de la collecte</Button>
    </Card>
    <Card><h2>Période d’analyse</h2>
      <Filters fields={period} initial={defaultDates()} apply={next => { setValues(next); refresh() }} refresh={refresh} />
    </Card>
    <ReadState result={result} />
    {summary && <>
      <Metrics items={[[ 'Événements Keycloak', summary.events, 'calendar' ], ['Connexions réussies', summary.success, 'users'],
        ['Échecs de connexion', summary.failures, 'shield'], ['Alertes à traiter', summary.pending, 'alert']]} />
      <div className={dashboardStyles.panels}>
      <Card><h2>Activité d’authentification (UTC)</h2>
        {summary.days.length ? <ActivityChart labels={summary.days.map(day => day.day)} series={[
          { label: 'Connexions réussies', values: summary.days.map(day => day.success) },
          { label: 'Échecs de connexion', values: summary.days.map(day => day.failures) },
        ]} /> : <p>Aucune activité sur la période.</p>}
      </Card>
      <Card><h2>Répartition des alertes</h2>
        <DonutChart items={[
          { label: 'Haute', count: summary.severity.Haute ?? 0, tone: 'danger' },
          { label: 'Moyenne', count: summary.severity.Moyenne ?? 0, tone: 'warning' },
          { label: 'Faible', count: summary.severity.Faible ?? 0, tone: 'neutral' },
        ]} />
        <p>{summary.handled} acquittées · {summary.activeUsers} utilisateurs connectés · {summary.scored} événements évalués par ML</p>
      </Card>
      </div>
      <div className={dashboardStyles.panels}>
      <Card><h2>Événements récents</h2>
        <DataTable label="Événements récents" columns={['Date', 'Type', 'Utilisateur']} rows={summary.recentEvents.map(item => ({
          id: item.id, cells: [displayDate(item.date), <span title={item.kind}>{eventNames[item.kind] ?? item.kind}</span>, item.actor ? <Identifier value={item.actor} /> : 'Utilisateur inconnu'],
        }))} />
      </Card>
      <Card><h2>Alertes récentes</h2>
        <DataTable label="Alertes récentes" columns={['Date', 'Déclencheur', 'Sévérité', 'Statut', 'Détail']} rows={summary.recent.map(item => ({
          id: item.id, cells: [displayDate(item.date), item.rule, <SeverityBadge severity={item.severity} />, item.handled_at ? 'Acquittée' : 'À traiter',
            <a href={`#/alerts?alert=${encodeURIComponent(item.id)}`}>Consulter</a>],
        }))} />
      </Card>
      </div>
    </>}
  </>
}

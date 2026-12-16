import { ModelComparison } from './ModelComparison'
import { useState } from 'react'
import type { ModelService } from '../../api/securityBackend'
import { Icon } from '../../components/ui/Icon'
import importStyles from './ModelsPage.module.css'
import { Badge } from '../../components/ui/Badge'
import { Button } from '../../components/ui/Button'
import { Card } from '../../components/ui/Card'
import { DataTable, Field, Modal, Notice, PageTitle } from '../../components/ui/Workspace'
import styles from '../../components/ui/Workspace.module.css'
import { useAction } from '../../hooks/useAction'
import { displayDate } from '../../utils/format'

const percent = new Intl.NumberFormat('fr-FR', { style: 'percent' })

export function ModelsPage({ service, refresh }: { service: ModelService; refresh: () => void | Promise<void> }) {
  const [decision, setDecision] = useState<{ version: number; approve: boolean }>()
  const [file, setFile] = useState<File>()
  const [dragging, setDragging] = useState(false)
  const { notice, pending, run } = useAction(refresh)
  const datasets = service.datasets()
  const models = service.models()
  const active = models.find(model => model.status === 'Actif')
  const [comparison, setComparison] = useState<number>()
  const selected = models.find(model => model.version === comparison) ?? models.find(model => model.evaluation)
  return <>
    <PageTitle title="Modèles de détection" description="Importez un CSV synthétique et examinez les métriques avant de décider de son activation." />
    <Notice value={decision ? undefined : notice} />
    <Card><h2>Importer un dataset</h2>
      <p>CSV numérique séparé par des virgules. Limite de 2 Mo.</p>
      <details><summary>Colonnes du fichier CSV</summary>
        <p><code>failures,attempts,hour,unusual_ip,is_anomaly</code></p>
        <p>Échecs et tentatives sur dix minutes, heure UTC, IP inhabituelle et annotation binaire. L’annotation sert à l’évaluation.</p>
      </details>
      {service.downloadSynthetic && <Button variant="secondary" disabled={pending} onClick={() => void run(async () => {
        if (!service.downloadSynthetic) return
        const url = URL.createObjectURL(await service.downloadSynthetic())
        const link = document.createElement('a')
        link.href = url
        link.download = 'phs-dia-synthetique.csv'
        link.click()
        setTimeout(() => URL.revokeObjectURL(url), 1000)
      }, 'Dataset synthétique téléchargé.')}>Télécharger un exemple synthétique</Button>}
      <form className={styles.stack} onSubmit={event => {
        event.preventDefault()
        const form = event.currentTarget
        if (file) void run(() => service.importDataset(file), 'Dataset synthétique importé.', () => {
          form.reset()
          setFile(undefined)
        })
      }}>
        <div className={importStyles.drop} data-active={dragging} onDragOver={event => {
          event.preventDefault()
          if (!pending) setDragging(true)
        }} onDragLeave={() => setDragging(false)} onDrop={event => {
          event.preventDefault()
          setDragging(false)
          if (!pending) setFile(event.dataTransfer.files[0])
        }}>
          <strong><Icon name="upload" /> Déposer un fichier CSV</strong>
          <Field label="Ou sélectionner un fichier CSV"><input type="file" name="dataset" accept=".csv,text/csv" disabled={pending}
            onChange={event => setFile(event.currentTarget.files?.[0])} /></Field>
          <p aria-live="polite">{file ? `Fichier sélectionné · ${file.name} · ${file.size} octets` : 'Aucun fichier sélectionné.'}</p>
        </div>
        <div><Button type="submit" disabled={pending || !file}>{pending ? 'Traitement…' : 'Importer'}</Button></div>
      </form>
    </Card>
    <Card><h2>Datasets importés</h2><DataTable label="Datasets importés" columns={['Fichier', 'Taille', 'Lignes', 'Importé le', 'Importateur', 'Action']} rows={datasets.map(item => ({
      id: item.id, cells: [item.name, `${item.size} octets`, item.rows, displayDate(item.date), item.actor,
        <Button variant="secondary" disabled={pending} onClick={() => void run(() => service.train(item.id), service.downloadSynthetic ? 'Réentraînement terminé.' : 'Réentraînement simulé terminé.')}>Réentraîner</Button>],
    }))} /></Card>
    <Card><h2>Historique des versions</h2>
      <p><Badge tone={active ? "success" : "neutral"}>{active ? `Modèle actif · Isolation Forest v${active.version}` : 'Aucun modèle actif'}</Badge></p><DataTable label="Versions" columns={['Version', 'Dataset', 'Date', 'Exactitude (entraînement)', 'Exactitude (test)', 'État', 'Décision']} rows={models.map(model => ({
      id: String(model.version), cells: [`v${model.version}`, datasets.find(item => item.id === model.datasetId)?.name, displayDate(model.date),
        percent.format(model.train), percent.format(model.test), <Badge tone={model.status === 'Actif' ? 'success' : 'neutral'}>{model.status}</Badge>,
        <div className={styles.actions}>
          {model.evaluation && <Button variant="secondary" onClick={() => setComparison(model.version)}>Évaluation</Button>}
          {model.status === 'Entraîné' && <>
            <Button disabled={Boolean(service.downloadSynthetic && (!model.evaluation || model.evaluation.activeVersion !== (active?.version ?? null)))}
              onClick={() => setDecision({ version: model.version, approve: true })}>{service.downloadSynthetic ? 'Approuver' : 'Valider'}</Button>
            <Button variant="secondary" onClick={() => setDecision({ version: model.version, approve: false })}>Rejeter</Button>
          </>}
        </div>],
    }))} /></Card>
    {selected?.evaluation && <>
      <Card><h2>Portée de l’évaluation</h2><p>Les métriques mesurent des résultats sur jeux synthétiques. L’efficacité en conditions hospitalières reste à évaluer.</p></Card>
      {selected.status === 'Entraîné' && selected.evaluation.activeVersion !== (active?.version ?? null)
        && <Notice value={{ error: true, message: 'Le modèle actif a changé depuis cette comparaison. Réentraînez le candidat avant de l’approuver.' }} />}
      <ModelComparison version={selected.version} evaluation={selected.evaluation} />
    </>}
    {decision && <Modal title={`${decision.approve ? 'Valider' : 'Rejeter'} la version v${decision.version}`} close={() => setDecision(undefined)}>
      <p>{decision.approve ? (service.downloadSynthetic ? 'Cette version remplacera le modèle actif après confirmation.' : 'Cette version remplacera le modèle actif dans la simulation.') : 'Cette version sera conservée dans l’historique avec le statut Rejeté.'}</p>
      <Notice value={notice?.error ? notice : undefined} /><Button disabled={pending} onClick={() => void run(
        () => service.decide(decision.version, decision.approve), 'Décision enregistrée.', () => setDecision(undefined),
      )}>Confirmer la décision</Button>
    </Modal>}
  </>
}

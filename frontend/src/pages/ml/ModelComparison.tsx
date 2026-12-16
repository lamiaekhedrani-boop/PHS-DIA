import { Card } from '../../components/ui/Card'
import { DataTable } from '../../components/ui/Workspace'
import type { ModelEvaluation, ModelMetrics } from '../../types/security'

const fields = ['accuracy', 'precision', 'recall', 'f1'] as const
const titles = ['Exactitude', 'Précision', 'Rappel', 'F1']
const percentage = new Intl.NumberFormat('fr-FR', { style: 'percent', maximumFractionDigits: 1 })
const signedPoints = new Intl.NumberFormat('fr-FR', { signDisplay: 'always', maximumFractionDigits: 1 })

function format(value: number | null) {
  return value === null ? 'Indéfinie' : percentage.format(value)
}

function cells(metrics: ModelMetrics) {
  return [...fields.map(key => format(metrics[key])), metrics.normal, metrics.anomaly,
    metrics.tn, metrics.fp, metrics.fn, metrics.tp]
}

export function ModelComparison({ version, evaluation }: { version: number; evaluation: ModelEvaluation }) {
  const { benchmark, train, test, activeVersion, comparisonState } = evaluation
  const rows = [
    { id: 'train', cells: ['Candidat · entraînement', ...cells(train)] },
    { id: 'test', cells: ['Candidat · test interne', ...cells(test)] },
    { id: 'candidate', cells: ['Candidat · benchmark', ...cells(benchmark.candidate)] },
  ]
  if (benchmark.active) rows.push({ id: 'active', cells: [`Actif v${activeVersion} · benchmark`, ...cells(benchmark.active)] })
  const recall = benchmark.delta.recall
  const f1 = benchmark.delta.f1
  const recommendation = comparisonState === 'no_active' ? 'Aucun modèle actif à comparer.'
    : comparisonState === 'incompatible' ? 'Le modèle actif est incompatible avec la recette ou les caractéristiques disponibles.'
    : recall !== undefined && recall < 0 ? 'Le rappel baisse. Examinez les anomalies manquées avant de décider.'
    : f1 !== undefined && f1 > 0 && recall !== undefined
      ? 'Le F1 progresse et le rappel se maintient ou augmente. Vérifiez aussi le nombre de fausses alertes.'
      : 'Les résultats demandent une revue des faux positifs et des faux négatifs.'
  return <Card>
    <h2>Évaluation de la version {version}</h2>
    <p>{evaluation.recipe} · {evaluation.featureVersion} · Scikit-learn {evaluation.sklearn}</p>
    <p>{Object.entries(evaluation.parameters).map(([key, value]) => `${key} = ${value}`).join(' · ')} · seuil {evaluation.threshold}</p>
    <p>Dataset importé · SHA-256 <code style={{ overflowWrap: 'anywhere' }}>{evaluation.datasetSha256}</code></p>
    <p>Benchmark {benchmark.version} · SHA-256 <code style={{ overflowWrap: 'anywhere' }}>{benchmark.sha256}</code></p>
    <DataTable label="Métriques et matrices de confusion" columns={['Jeu', ...titles, 'Normales', 'Anomalies',
      'Vrais négatifs', 'Faux positifs', 'Faux négatifs', 'Vrais positifs']} rows={rows} />
    {benchmark.active && <p>Écart candidat – actif sur le benchmark · {fields.map((key, index) => {
      const value = benchmark.delta[key]
      return `${titles[index]} ${value === undefined ? 'indéfini' : `${signedPoints.format(value * 100)} points`}`
    }).join(' · ')}</p>}
    <p>{recommendation}</p>
  </Card>
}

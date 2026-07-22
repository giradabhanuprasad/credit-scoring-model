/**
 * pages/MetricsPage.jsx
 * ML model performance dashboard — ROC-AUC, precision, recall, F1,
 * confusion matrices, and feature importance chart.
 */
import { useEffect, useState } from 'react'
import {
  RadarChart, Radar, PolarGrid, PolarAngleAxis,
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell,
} from 'recharts'
import { metricsAPI } from '../utils/api'
import { Spinner, Alert } from '../components/ui'

const MODEL_LABEL = {
  logistic_regression: 'Logistic Reg.',
  decision_tree:       'Decision Tree',
  random_forest:       'Random Forest',
}
const COLORS = ['#6366f1', '#10b981', '#f59e0b']

function pillClass(v) {
  const n = parseFloat(v)
  if (n >= 0.95) return 'text-emerald-400 font-bold'
  if (n >= 0.88) return 'text-indigo-400 font-semibold'
  if (n >= 0.75) return 'text-amber-400'
  return 'text-rose-400'
}

export default function MetricsPage() {
  const [data, setData]     = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError]   = useState('')

  useEffect(() => {
    metricsAPI.live()
      .then(r => setData(r.data))
      .catch(() => setError('Could not load metrics. Is the backend running?'))
      .finally(() => setLoading(false))
  }, [])

  if (loading) return <div className="flex justify-center py-20"><Spinner size="lg" className="text-indigo-400" /></div>
  if (error)   return <div className="p-6"><Alert type="error" message={error} /></div>
  if (!data)   return null

  const { metrics, feature_importance } = data
  const modelNames = Object.keys(metrics)

  // Radar data
  const METRIC_KEYS = ['accuracy', 'precision', 'recall', 'f1_score', 'roc_auc']
  const radarData = METRIC_KEYS.map(k => {
    const row = { metric: k.replace('_', ' ').toUpperCase() }
    modelNames.forEach(n => { row[n] = parseFloat((metrics[n][k] * 100).toFixed(1)) })
    return row
  })

  // Bar data for AUC
  const barData = modelNames.map((n, i) => ({
    name:  MODEL_LABEL[n],
    auc:   parseFloat((metrics[n].roc_auc * 100).toFixed(2)),
    color: COLORS[i],
  }))

  // Feature importance top 12
  const fiEntries = Object.entries(feature_importance)
    .slice(0, 12)
    .map(([f, v]) => ({ name: f.replace(/_/g, ' '), val: v }))
  const maxFi = fiEntries[0]?.val || 1

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-black text-white">ML Model Performance</h1>
        <p className="text-slate-400 text-sm mt-1">
          Evaluated on 3,000-sample stratified hold-out test set. Trained with SMOTE + 5-fold CV.
        </p>
      </div>

      {/* Performance table */}
      <div className="card overflow-hidden p-0">
        <div className="px-6 py-4 border-b border-slate-700">
          <h2 className="text-sm font-semibold text-slate-300">Evaluation Metrics</h2>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-slate-700 text-left">
                {['Model', 'Accuracy', 'Precision', 'Recall', 'F1 Score', 'ROC-AUC', 'CV AUC (5-fold)'].map(h => (
                  <th key={h} className="px-5 py-3.5 text-xs font-semibold text-slate-400 uppercase tracking-wide whitespace-nowrap">{h}</th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-700/50">
              {modelNames.map((name, i) => {
                const m = metrics[name]
                return (
                  <tr key={name} className="hover:bg-slate-800/40 transition-colors">
                    <td className="px-5 py-4">
                      <div className="flex items-center gap-2">
                        <span className="w-2 h-2 rounded-full" style={{ background: COLORS[i] }} />
                        <span className="font-semibold text-white">{MODEL_LABEL[name]}</span>
                      </div>
                    </td>
                    {['accuracy', 'precision', 'recall', 'f1_score', 'roc_auc'].map(k => (
                      <td key={k} className={`px-5 py-4 font-mono ${pillClass(m[k])}`}>
                        {(m[k] * 100).toFixed(1)}%
                      </td>
                    ))}
                    <td className="px-5 py-4 text-slate-300 font-mono text-xs whitespace-nowrap">
                      {m.cv_auc_mean ? `${(m.cv_auc_mean * 100).toFixed(2)}% ± ${(m.cv_auc_std * 100).toFixed(2)}%` : '—'}
                    </td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        </div>
      </div>

      {/* Charts row */}
      <div className="grid lg:grid-cols-2 gap-6">
        {/* Radar */}
        <div className="card space-y-4">
          <h2 className="text-sm font-semibold text-slate-300">Metrics Radar</h2>
          <ResponsiveContainer width="100%" height={260}>
            <RadarChart data={radarData}>
              <PolarGrid stroke="#1e2d4a" />
              <PolarAngleAxis dataKey="metric" tick={{ fill: '#64748b', fontSize: 10 }} />
              {modelNames.map((n, i) => (
                <Radar key={n} dataKey={n} stroke={COLORS[i]} fill={COLORS[i]} fillOpacity={0.15} />
              ))}
            </RadarChart>
          </ResponsiveContainer>
          <div className="flex gap-5 justify-center">
            {modelNames.map((n, i) => (
              <div key={n} className="flex items-center gap-1.5 text-xs text-slate-400">
                <span className="w-2.5 h-2.5 rounded-full" style={{ background: COLORS[i] }} />
                {MODEL_LABEL[n]}
              </div>
            ))}
          </div>
        </div>

        {/* ROC-AUC bar */}
        <div className="card space-y-4">
          <h2 className="text-sm font-semibold text-slate-300">ROC-AUC Comparison</h2>
          <ResponsiveContainer width="100%" height={260}>
            <BarChart data={barData} layout="vertical" margin={{ left: 10, right: 20 }}>
              <XAxis
                type="number"
                domain={[90, 100]}
                tick={{ fill: '#64748b', fontSize: 11 }}
                unit="%"
              />
              <YAxis
                type="category"
                dataKey="name"
                tick={{ fill: '#94a3b8', fontSize: 12 }}
                width={105}
              />
              <Tooltip
                contentStyle={{ background: '#111827', border: '1px solid #334155', borderRadius: 8 }}
                formatter={v => [`${v}%`, 'ROC-AUC']}
                cursor={{ fill: 'rgba(99,102,241,0.08)' }}
              />
              <Bar dataKey="auc" radius={[0, 6, 6, 0]}>
                {barData.map((d, i) => <Cell key={i} fill={d.color} />)}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Feature importance */}
      <div className="card space-y-5">
        <div>
          <h2 className="text-sm font-semibold text-slate-300">Feature Importance</h2>
          <p className="text-xs text-slate-500 mt-1">Gini impurity reduction — Random Forest</p>
        </div>
        <div className="space-y-3">
          {fiEntries.map(({ name, val }, i) => (
            <div key={name} className="flex items-center gap-3">
              <span className="w-6 text-xs text-slate-500 text-right font-mono">{i + 1}</span>
              <span className="w-44 text-xs text-slate-300 capitalize truncate">{name}</span>
              <div className="flex-1 h-2 rounded-full bg-slate-800 overflow-hidden">
                <div
                  className="h-full rounded-full transition-all duration-700"
                  style={{
                    width: `${(val / maxFi) * 100}%`,
                    background: i < 3 ? '#6366f1' : i < 7 ? '#818cf8' : '#3730a3',
                  }}
                />
              </div>
              <span className="w-12 text-right text-xs font-mono text-slate-400">
                {(val * 100).toFixed(2)}%
              </span>
            </div>
          ))}
        </div>
      </div>

      {/* Confusion matrices */}
      <div className="grid sm:grid-cols-3 gap-4">
        {modelNames.map((name, ci) => {
          const cm = metrics[name].confusion_matrix
          if (!cm) return null
          const [[tn, fp], [fn, tp]] = cm
          const total = tn + fp + fn + tp
          const cells = [
            { l: 'True Neg.', v: tn, good: true  },
            { l: 'False Pos.',v: fp, good: false },
            { l: 'False Neg.',v: fn, good: false },
            { l: 'True Pos.', v: tp, good: true  },
          ]
          return (
            <div key={name} className="card space-y-3">
              <h3 className="text-xs font-semibold text-slate-400 uppercase tracking-wide">
                {MODEL_LABEL[name]}
              </h3>
              <div className="grid grid-cols-2 gap-2">
                {cells.map(({ l, v, good }) => (
                  <div
                    key={l}
                    className={`rounded-lg p-3 text-center ${
                      good
                        ? 'bg-emerald-950/40 border border-emerald-700/30'
                        : 'bg-rose-950/30 border border-rose-700/20'
                    }`}
                  >
                    <p className={`text-xl font-black ${good ? 'text-emerald-400' : 'text-rose-400'}`}>{v}</p>
                    <p className="text-xs text-slate-500 mt-0.5">{l}</p>
                    <p className="text-xs text-slate-600">{((v / total) * 100).toFixed(1)}%</p>
                  </div>
                ))}
              </div>
            </div>
          )
        })}
      </div>
    </div>
  )
}

/**
 * components/loan/ScoreResult.jsx
 * Full credit score result panel with gauge, risk badge, probabilities, and SHAP.
 */
import ScoreGauge from '../ui/ScoreGauge'
import SHAPPanel   from '../explainer/SHAPPanel'
import { Badge }   from '../ui'

const BAND_COLOR = {
  'Exceptional': '#00C853',
  'Very Good':   '#64DD17',
  'Good':        '#FFD600',
  'Fair':        '#FF6D00',
  'Poor':        '#f43f5e',
}

export default function ScoreResult({ data }) {
  if (!data) return null
  const { credit_score: cs } = data
  if (!cs) return null

  const color   = BAND_COLOR[cs.credit_band] || '#6366f1'
  const isLow   = cs.risk_label === 'LOW RISK'
  const appStatus = data.status

  return (
    <div className="space-y-6">
      {/* Header card */}
      <div className="card">
        <div className="flex flex-col items-center gap-6 sm:flex-row sm:items-start">
          <ScoreGauge score={cs.score} band={cs.credit_band} color={color} />

          <div className="flex-1 space-y-4 text-center sm:text-left">
            <div>
              <div className="flex items-center justify-center sm:justify-start gap-3 flex-wrap">
                <Badge
                  label={cs.risk_label}
                  variant={isLow ? 'success' : 'danger'}
                />
                <Badge
                  label={appStatus}
                  variant={appStatus}
                />
              </div>
              <p className="text-slate-400 text-sm mt-2">
                Powered by <strong className="text-indigo-400">{cs.model_used.replace(/_/g,' ')}</strong>
                {' '}· v{data.credit_score?.model_version || '1.0.0'}
              </p>
            </div>

            {/* Probability pills */}
            <div className="grid grid-cols-2 gap-3">
              <div className="bg-emerald-950/40 border border-emerald-700/30 rounded-lg p-3 text-center">
                <p className="text-2xl font-black text-emerald-400">
                  {(cs.creditworthy_probability * 100).toFixed(1)}%
                </p>
                <p className="text-xs text-slate-400 mt-0.5">Creditworthy</p>
              </div>
              <div className="bg-rose-950/40 border border-rose-700/30 rounded-lg p-3 text-center">
                <p className="text-2xl font-black text-rose-400">
                  {(cs.default_probability * 100).toFixed(1)}%
                </p>
                <p className="text-xs text-slate-400 mt-0.5">Default Risk</p>
              </div>
            </div>

            {/* Score scale */}
            <div>
              <div className="flex justify-between text-xs text-slate-500 mb-1.5">
                <span>300 Poor</span>
                <span>580 Fair</span>
                <span>670 Good</span>
                <span>850 Exceptional</span>
              </div>
              <div className="h-2 rounded-full bg-slate-800 relative overflow-hidden">
                <div
                  className="h-full rounded-full transition-all duration-1000"
                  style={{
                    width: `${((cs.score - 300) / 550) * 100}%`,
                    background: `linear-gradient(to right, #f43f5e, #f59e0b, #10b981)`,
                  }}
                />
                {/* Score marker */}
                <div
                  className="absolute top-0 h-full w-0.5 bg-white/80"
                  style={{ left: `${((cs.score - 300) / 550) * 100}%` }}
                />
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* SHAP explanation */}
      {cs.top_factors?.length > 0 && (
        <SHAPPanel factors={cs.top_factors} recommendation={cs.recommendation} />
      )}
    </div>
  )
}

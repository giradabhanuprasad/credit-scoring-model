/**
 * components/explainer/SHAPPanel.jsx
 * Renders the SHAP top-factors waterfall with colour-coded impact bars.
 * Risk factors (positive SHAP → increases default probability) are red.
 * Protective factors (negative SHAP → reduces default probability) are green.
 */
export default function SHAPPanel({ factors = [], recommendation }) {
  if (!factors.length) return null

  const maxAbs = Math.max(...factors.map(f => Math.abs(f.shap_value)), 0.001)

  return (
    <div className="card space-y-5">
      <div>
        <h3 className="font-semibold text-white">Decision Explanation</h3>
        <p className="text-sm text-slate-400 mt-1">
          SHAP values show how each factor pushed the prediction toward or away from default.
        </p>
      </div>

      {/* Factor bars */}
      <div className="space-y-3">
        {factors.map((f, i) => {
          const isRisk = f.direction === 'risk'
          const pct    = (Math.abs(f.shap_value) / maxAbs) * 100
          const color  = isRisk ? '#f43f5e' : '#10b981'
          const bg     = isRisk ? 'bg-rose-500/20' : 'bg-emerald-500/20'

          return (
            <div key={i} className="space-y-1">
              <div className="flex items-center justify-between text-xs">
                <span className="text-slate-300 font-medium">{f.feature}</span>
                <div className="flex items-center gap-2">
                  <span className="text-slate-500">Value: {formatValue(f.feature, f.value)}</span>
                  <span className="font-mono font-semibold" style={{ color }}>
                    {isRisk ? '+' : ''}{f.shap_value.toFixed(3)}
                  </span>
                </div>
              </div>
              <div className="h-2 rounded-full bg-slate-800 overflow-hidden">
                <div
                  className="h-full rounded-full transition-all duration-700"
                  style={{ width: `${pct}%`, background: color, opacity: 0.85 }}
                />
              </div>
              <p className="text-xs text-slate-500">
                {isRisk
                  ? `↑ Increases default risk`
                  : `↓ Reduces default risk`}
              </p>
            </div>
          )
        })}
      </div>

      {/* Legend */}
      <div className="flex gap-6 pt-2 border-t border-slate-700">
        <div className="flex items-center gap-2 text-xs text-slate-400">
          <span className="w-3 h-3 rounded-full bg-rose-500/70" />
          Risk factor
        </div>
        <div className="flex items-center gap-2 text-xs text-slate-400">
          <span className="w-3 h-3 rounded-full bg-emerald-500/70" />
          Protective factor
        </div>
      </div>

      {/* Recommendation */}
      {recommendation && (
        <div className="bg-indigo-950/40 border border-indigo-700/30 rounded-lg p-4">
          <p className="text-xs text-indigo-400 uppercase font-semibold tracking-wide mb-2">
            Recommendation
          </p>
          <p className="text-sm text-slate-200 leading-relaxed">{recommendation}</p>
        </div>
      )}
    </div>
  )
}

function formatValue(feature, value) {
  if (feature.includes('Income') || feature.includes('Debt') ||
      feature.includes('Expenses') || feature.includes('Savings') ||
      feature.includes('Balance'))
    return `₹${value.toLocaleString('en-IN')}`
  if (feature.includes('Ratio') || feature.includes('Utilisation'))
    return `${(value * 100).toFixed(1)}%`
  if (feature.includes('Score'))
    return value.toFixed(1)
  return value
}

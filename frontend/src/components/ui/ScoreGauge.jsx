/**
 * components/ui/ScoreGauge.jsx
 * Animated circular FICO-style credit score gauge.
 */
export default function ScoreGauge({ score, band, color, size = 180 }) {
  const min = 300, max = 850
  const pct = ((score - min) / (max - min)) * 100
  const strokeW = 14
  const r = (size / 2) - strokeW
  const circ = 2 * Math.PI * r
  const dash = (pct / 100) * circ

  return (
    <div className="flex flex-col items-center gap-3 animate-score">
      <div className="relative" style={{ width: size, height: size }}>
        {/* Background track */}
        <svg width={size} height={size} className="rotate-[-90deg]">
          <circle
            cx={size / 2} cy={size / 2} r={r}
            fill="none" stroke="#1e2d4a" strokeWidth={strokeW}
          />
          {/* Progress arc */}
          <circle
            cx={size / 2} cy={size / 2} r={r}
            fill="none" stroke={color} strokeWidth={strokeW}
            strokeDasharray={`${dash} ${circ - dash}`}
            strokeLinecap="round"
            style={{ transition: 'stroke-dasharray 1.2s cubic-bezier(0.4,0,0.2,1)' }}
          />
        </svg>
        {/* Center text */}
        <div className="absolute inset-0 flex flex-col items-center justify-center">
          <span className="text-4xl font-black text-white leading-none" style={{ color }}>
            {score}
          </span>
          <span className="text-xs text-slate-400 mt-1">/ 850</span>
        </div>
      </div>
      <div className="text-center">
        <p className="text-lg font-bold" style={{ color }}>{band}</p>
        <p className="text-xs text-slate-500 mt-0.5">Credit Score</p>
      </div>
    </div>
  )
}

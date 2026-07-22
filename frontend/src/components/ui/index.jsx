/**
 * components/ui/index.jsx
 * Shared primitive UI components used throughout the app.
 */
import { forwardRef } from 'react'

// ── Spinner ───────────────────────────────────────────────────────────────────
export function Spinner({ size = 'md', className = '' }) {
  const s = { sm: 'h-4 w-4', md: 'h-6 w-6', lg: 'h-10 w-10' }[size]
  return (
    <svg
      className={`animate-spin ${s} ${className}`}
      xmlns="http://www.w3.org/2000/svg"
      fill="none"
      viewBox="0 0 24 24"
    >
      <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
      <path className="opacity-75" fill="currentColor"
        d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
    </svg>
  )
}

// ── Alert ─────────────────────────────────────────────────────────────────────
export function Alert({ type = 'error', message }) {
  if (!message) return null
  const styles = {
    error:   'bg-red-950/40 border-red-700/50 text-red-300',
    success: 'bg-emerald-950/40 border-emerald-700/50 text-emerald-300',
    warning: 'bg-amber-950/40 border-amber-700/50 text-amber-300',
    info:    'bg-indigo-950/40 border-indigo-700/50 text-indigo-300',
  }
  return (
    <div className={`rounded-lg border px-4 py-3 text-sm font-medium ${styles[type]}`}>
      {message}
    </div>
  )
}

// ── Input ─────────────────────────────────────────────────────────────────────
export const Input = forwardRef(function Input(
  { label, error, hint, className = '', ...props },
  ref
) {
  return (
    <div className="flex flex-col gap-1.5">
      {label && <label className="label">{label}</label>}
      <input ref={ref} className={`input-field ${error ? 'border-red-500' : ''} ${className}`} {...props} />
      {hint  && <p className="text-xs text-slate-500">{hint}</p>}
      {error && <p className="text-xs text-red-400">{error}</p>}
    </div>
  )
})

// ── Select ────────────────────────────────────────────────────────────────────
export const Select = forwardRef(function Select(
  { label, error, children, className = '', ...props },
  ref
) {
  return (
    <div className="flex flex-col gap-1.5">
      {label && <label className="label">{label}</label>}
      <select
        ref={ref}
        className={`input-field ${error ? 'border-red-500' : ''} ${className}`}
        {...props}
      >
        {children}
      </select>
      {error && <p className="text-xs text-red-400">{error}</p>}
    </div>
  )
})

// ── Badge ─────────────────────────────────────────────────────────────────────
export function Badge({ label, variant = 'default' }) {
  const styles = {
    default:    'bg-slate-700 text-slate-300',
    success:    'bg-emerald-900/60 text-emerald-300 border border-emerald-700/50',
    danger:     'bg-red-900/60 text-red-300 border border-red-700/50',
    warning:    'bg-amber-900/60 text-amber-300 border border-amber-700/50',
    info:       'bg-indigo-900/60 text-indigo-300 border border-indigo-700/50',
    approved:   'bg-emerald-900/60 text-emerald-300 border border-emerald-700/50',
    rejected:   'bg-red-900/60 text-red-300 border border-red-700/50',
    pending:    'bg-slate-700/60 text-slate-300',
    processing: 'bg-blue-900/60 text-blue-300 border border-blue-700/50',
    review:     'bg-amber-900/60 text-amber-300 border border-amber-700/50',
  }
  return (
    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold uppercase tracking-wide ${styles[variant] || styles.default}`}>
      {label}
    </span>
  )
}

// ── Stat card ─────────────────────────────────────────────────────────────────
export function StatCard({ label, value, sub, accent = '#6366f1' }) {
  return (
    <div className="card flex flex-col gap-1">
      <p className="text-xs text-slate-400 uppercase tracking-wide">{label}</p>
      <p className="text-2xl font-black" style={{ color: accent }}>{value}</p>
      {sub && <p className="text-xs text-slate-500">{sub}</p>}
    </div>
  )
}

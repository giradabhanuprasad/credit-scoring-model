/**
 * pages/ApplicationDetailPage.jsx
 * Full detail view for a single loan application:
 *   - Credit score gauge
 *   - SHAP explanation panel
 *   - Raw financial inputs table
 */
import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import { loanAPI } from '../utils/api'
import ScoreResult from '../components/loan/ScoreResult'
import { Spinner, Alert } from '../components/ui'

const FIELD_LABELS = {
  age:                   'Age',
  annual_income:         'Annual Income',
  employment_years:      'Employment Years',
  num_credit_lines:      'Open Credit Lines',
  credit_utilization:    'Credit Utilisation',
  num_late_payments:     'Late Payments (24 mo)',
  num_derogatory_marks:  'Derogatory Marks',
  total_debt:            'Total Debt',
  monthly_expenses:      'Monthly Expenses',
  savings_balance:       'Savings Balance',
  num_credit_inquiries:  'Credit Inquiries (12 mo)',
  loan_to_income_ratio:  'Loan-to-Income Ratio',
  debt_to_income_ratio:  'Debt-to-Income Ratio',
  payment_history_score: 'Payment History Score',
  credit_age_months:     'Credit Age (months)',
  num_accounts:          'Total Accounts',
}

function fmt(key, val) {
  if (['annual_income','total_debt','monthly_expenses','savings_balance','loan_amount'].includes(key))
    return `₹${Number(val).toLocaleString('en-IN')}`
  if (['credit_utilization','loan_to_income_ratio','debt_to_income_ratio'].includes(key))
    return `${(val * 100).toFixed(1)}%`
  if (key === 'payment_history_score') return `${val} / 100`
  return val
}

export default function ApplicationDetailPage() {
  const { id } = useParams()
  const [app, setApp]     = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    loanAPI.detail(id)
      .then(r => setApp(r.data))
      .catch(() => setError('Application not found or access denied.'))
      .finally(() => setLoading(false))
  }, [id])

  if (loading) return <div className="flex justify-center py-20"><Spinner size="lg" className="text-indigo-400" /></div>
  if (error)   return <div className="p-6"><Alert type="error" message={error} /></div>
  if (!app)    return null

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <Link to="/dashboard/history" className="text-xs text-indigo-400 hover:text-indigo-300">
            ← Back to History
          </Link>
          <h1 className="text-2xl font-black text-white mt-1">{app.loan_purpose}</h1>
          <p className="text-slate-400 text-sm mt-0.5">
            ₹{app.loan_amount.toLocaleString('en-IN')} ·{' '}
            {new Date(app.created_at).toLocaleDateString('en-IN', {
              weekday: 'short', day: '2-digit', month: 'long', year: 'numeric',
            })}
          </p>
        </div>
      </div>

      {/* Score + SHAP */}
      {app.credit_score && <ScoreResult data={app} />}

      {/* Raw inputs table */}
      <div className="card space-y-4">
        <h2 className="text-sm font-semibold text-slate-300">Financial Profile Submitted</h2>
        <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 gap-3">
          {Object.entries(FIELD_LABELS).map(([key, label]) => (
            <div key={key} className="bg-slate-800/40 rounded-lg p-3">
              <p className="text-xs text-slate-500 mb-0.5">{label}</p>
              <p className="text-sm font-semibold text-white">
                {fmt(key, app[key])}
              </p>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}

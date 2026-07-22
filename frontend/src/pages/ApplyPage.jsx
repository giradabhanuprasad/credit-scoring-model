/**
 * pages/ApplyPage.jsx
 * Loan application submission flow:
 *   1. Display LoanForm
 *   2. Show real-time credit score result + SHAP explanation
 */
import { useState } from 'react'
import { loanAPI } from '../utils/api'
import LoanForm   from '../components/loan/LoanForm'
import ScoreResult from '../components/loan/ScoreResult'

export default function ApplyPage() {
  const [result, setResult]   = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError]     = useState('')

  const onSubmit = async (data) => {
    setLoading(true)
    setError('')
    // Convert string inputs to numbers (react-hook-form valueAsNumber handles most)
    const payload = Object.fromEntries(
      Object.entries(data).map(([k, v]) => [k, typeof v === 'string' ? v : Number(v)])
    )
    try {
      const { data: app } = await loanAPI.submit(payload)
      setResult(app)
    } catch (err) {
      const detail = err.response?.data?.detail
      if (Array.isArray(detail)) {
        setError(detail.map(d => d.msg).join(', '))
      } else {
        setError(detail || 'Submission failed. Is the backend running?')
      }
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-black text-white">Apply for Credit Scoring</h1>
        <p className="text-slate-400 text-sm mt-1">
          Enter your financial details for an instant AI credit score with full SHAP explanation.
        </p>
      </div>

      <div className="grid gap-8 lg:grid-cols-2 lg:items-start">
        {/* Form */}
        <div>
          <LoanForm onSubmit={onSubmit} loading={loading} error={error} />
        </div>

        {/* Result */}
        <div className="lg:sticky lg:top-6">
          {result ? (
            <ScoreResult data={result} />
          ) : (
            <div className="card text-center py-16 text-slate-500">
              <p className="text-4xl mb-4">🏦</p>
              <p className="text-sm">
                Your credit score and SHAP explanation will appear here after submission.
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

/**
 * pages/HistoryPage.jsx
 * Paginated list of all loan applications with status and score.
 * Clicking a row opens the detail / result view.
 */
import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { loanAPI } from '../utils/api'
import { Badge, Spinner } from '../components/ui'

const BAND_COLOR = {
  'Exceptional': '#00C853', 'Very Good': '#64DD17',
  'Good': '#FFD600', 'Fair': '#FF6D00', 'Poor': '#f43f5e',
}

export default function HistoryPage() {
  const [page, setPage]       = useState(1)
  const [data, setData]       = useState({ items: [], total: 0, total_pages: 1 })
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    setLoading(true)
    loanAPI.list(page, 10)
      .then(r => setData(r.data))
      .finally(() => setLoading(false))
  }, [page])

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-black text-white">Application History</h1>
        <p className="text-slate-400 text-sm mt-1">{data.total} total applications</p>
      </div>

      {loading ? (
        <div className="flex justify-center py-16">
          <Spinner size="lg" className="text-indigo-400" />
        </div>
      ) : data.items.length === 0 ? (
        <div className="card text-center py-16">
          <p className="text-4xl mb-4">📭</p>
          <p className="text-slate-400">No applications yet.</p>
          <Link to="/dashboard/apply" className="btn-primary inline-flex mt-4">Apply Now</Link>
        </div>
      ) : (
        <div className="card overflow-hidden p-0">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-slate-700 text-left">
                {['Purpose', 'Amount', 'Score', 'Band', 'Status', 'Date'].map(h => (
                  <th key={h} className="px-5 py-3.5 text-xs font-semibold text-slate-400 uppercase tracking-wide">
                    {h}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-700/50">
              {data.items.map(app => (
                <tr
                  key={app.id}
                  className="hover:bg-slate-800/40 transition-colors cursor-pointer group"
                >
                  <td className="px-5 py-3.5 text-white font-medium">
                    <Link to={`/dashboard/history/${app.id}`} className="hover:text-indigo-400">
                      {app.loan_purpose}
                    </Link>
                  </td>
                  <td className="px-5 py-3.5 text-slate-300">
                    ₹{app.loan_amount.toLocaleString('en-IN')}
                  </td>
                  <td className="px-5 py-3.5">
                    {app.credit_score ? (
                      <span className="text-base font-black"
                        style={{ color: BAND_COLOR[app.credit_score.credit_band] }}>
                        {app.credit_score.score}
                      </span>
                    ) : '—'}
                  </td>
                  <td className="px-5 py-3.5 text-slate-400">
                    {app.credit_score?.credit_band || '—'}
                  </td>
                  <td className="px-5 py-3.5">
                    <Badge label={app.status} variant={app.status} />
                  </td>
                  <td className="px-5 py-3.5 text-slate-500 text-xs">
                    {new Date(app.created_at).toLocaleDateString('en-IN', {
                      day: '2-digit', month: 'short', year: 'numeric',
                    })}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>

          {/* Pagination */}
          {data.total_pages > 1 && (
            <div className="flex justify-end items-center gap-2 px-5 py-3.5 border-t border-slate-700">
              <button
                className="btn-secondary text-xs px-3 py-1.5 disabled:opacity-40"
                disabled={page === 1}
                onClick={() => setPage(p => p - 1)}
              >← Prev</button>
              <span className="text-xs text-slate-400">
                Page {page} of {data.total_pages}
              </span>
              <button
                className="btn-secondary text-xs px-3 py-1.5 disabled:opacity-40"
                disabled={page === data.total_pages}
                onClick={() => setPage(p => p + 1)}
              >Next →</button>
            </div>
          )}
        </div>
      )}
    </div>
  )
}

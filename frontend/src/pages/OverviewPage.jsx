/**
 * pages/OverviewPage.jsx
 * Dashboard landing — shows user's last application summary + quick actions.
 */
import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { loanAPI } from '../utils/api'
import { useAuthStore } from '../store/authStore'
import { StatCard, Badge, Spinner } from '../components/ui'

const BAND_COLOR = {
  'Exceptional': '#00C853', 'Very Good': '#64DD17',
  'Good': '#FFD600', 'Fair': '#FF6D00', 'Poor': '#f43f5e',
}

export default function OverviewPage() {
  const { user } = useAuthStore()
  const [apps, setApps] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loanAPI.list(1, 5).then(r => setApps(r.data.items)).finally(() => setLoading(false))
  }, [])

  const latest = apps[0]
  const cs = latest?.credit_score

  return (
    <div className="space-y-8">
      {/* Greeting */}
      <div>
        <h1 className="text-2xl font-black text-white">
          Good {greeting()}, {user?.full_name?.split(' ')[0]} 👋
        </h1>
        <p className="text-slate-400 text-sm mt-1">
          Here's your credit overview.
        </p>
      </div>

      {/* Stats row */}
      {cs && (
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          <StatCard
            label="Credit Score"
            value={cs.score}
            sub={cs.credit_band}
            accent={BAND_COLOR[cs.credit_band] || '#6366f1'}
          />
          <StatCard
            label="Risk Level"
            value={cs.risk_label === 'LOW RISK' ? 'Low' : 'High'}
            sub={`${(cs.creditworthy_probability * 100).toFixed(1)}% creditworthy`}
            accent={cs.risk_label === 'LOW RISK' ? '#10b981' : '#f43f5e'}
          />
          <StatCard
            label="Applications"
            value={apps.length}
            sub="Total submitted"
            accent="#818cf8"
          />
          <StatCard
            label="Last Status"
            value={latest.status.charAt(0).toUpperCase() + latest.status.slice(1)}
            sub={new Date(latest.created_at).toLocaleDateString()}
            accent="#f59e0b"
          />
        </div>
      )}

      {/* CTA if no applications */}
      {!loading && apps.length === 0 && (
        <div className="card text-center py-12 space-y-4">
          <p className="text-4xl">📋</p>
          <h3 className="text-lg font-bold text-white">No applications yet</h3>
          <p className="text-slate-400 text-sm max-w-sm mx-auto">
            Submit your first loan application to receive an instant AI-powered credit score with full explanation.
          </p>
          <Link to="/dashboard/apply" className="btn-primary inline-flex">
            Apply Now
          </Link>
        </div>
      )}

      {/* Recent applications */}
      {apps.length > 0 && (
        <div className="card space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="text-sm font-semibold text-slate-300">Recent Applications</h2>
            <Link to="/dashboard/history" className="text-xs text-indigo-400 hover:text-indigo-300">
              View all →
            </Link>
          </div>
          <div className="space-y-2">
            {apps.map(app => (
              <Link
                key={app.id}
                to={`/dashboard/history/${app.id}`}
                className="flex items-center justify-between py-3 px-3 rounded-lg bg-slate-800/40 hover:bg-slate-800/70 transition-colors group"
              >
                <div>
                  <p className="text-sm text-white font-medium">{app.loan_purpose}</p>
                  <p className="text-xs text-slate-500 mt-0.5">
                    ₹{app.loan_amount.toLocaleString('en-IN')} · {new Date(app.created_at).toLocaleDateString()}
                  </p>
                </div>
                <div className="flex items-center gap-3">
                  {app.credit_score && (
                    <span className="text-sm font-black" style={{ color: BAND_COLOR[app.credit_score.credit_band] }}>
                      {app.credit_score.score}
                    </span>
                  )}
                  <Badge label={app.status} variant={app.status} />
                </div>
              </Link>
            ))}
          </div>
        </div>
      )}

      {loading && (
        <div className="flex justify-center py-12">
          <Spinner size="lg" className="text-indigo-400" />
        </div>
      )}
    </div>
  )
}

function greeting() {
  const h = new Date().getHours()
  if (h < 12) return 'morning'
  if (h < 17) return 'afternoon'
  return 'evening'
}

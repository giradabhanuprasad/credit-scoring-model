/**
 * pages/LoginPage.jsx
 * User authentication page — email + password login form.
 */
import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useForm } from 'react-hook-form'
import { authAPI } from '../utils/api'
import { useAuthStore } from '../store/authStore'
import { Input, Alert, Spinner } from '../components/ui'

export default function LoginPage() {
  const navigate = useNavigate()
  const { login } = useAuthStore()
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const { register, handleSubmit, formState: { errors } } = useForm()

  const onSubmit = async (data) => {
    setLoading(true)
    setError('')
    try {
      const { data: tokens } = await authAPI.login(data)
      // Store tokens first so api.js can attach them
      useAuthStore.getState().setTokens(tokens.access_token, tokens.refresh_token)
      const { data: user } = await authAPI.me()
      login(tokens, user)
      navigate('/dashboard')
    } catch (err) {
      setError(err.response?.data?.detail || 'Login failed. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen flex">
      {/* Left panel */}
      <div className="hidden lg:flex w-1/2 bg-[#05070f] border-r border-slate-800 flex-col justify-center px-16">
        <div className="max-w-sm">
          <div className="w-12 h-12 rounded-xl bg-indigo-600 flex items-center justify-center text-white font-black text-xl mb-8">
            CS
          </div>
          <h1 className="text-3xl font-black text-white leading-tight mb-4">
            Real-time credit decisions powered by AI.
          </h1>
          <p className="text-slate-400 leading-relaxed">
            Our ensemble ML system analyses 20 financial features, provides a FICO-style
            credit score, and explains every decision using SHAP values.
          </p>
          <div className="mt-10 grid grid-cols-3 gap-4">
            {[
              { v: '99.1%', l: 'ROC-AUC' },
              { v: '3', l: 'Models' },
              { v: 'SHAP', l: 'Explainability' },
            ].map(({ v, l }) => (
              <div key={l} className="bg-slate-900/60 border border-slate-700/50 rounded-lg p-3 text-center">
                <p className="text-xl font-black text-indigo-400">{v}</p>
                <p className="text-xs text-slate-500 mt-0.5">{l}</p>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Right panel */}
      <div className="flex-1 flex items-center justify-center p-6">
        <div className="w-full max-w-sm space-y-6">
          <div>
            <h2 className="text-2xl font-black text-white">Welcome back</h2>
            <p className="text-slate-400 text-sm mt-1">Sign in to your account</p>
          </div>

          <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
            <Input
              label="Email"
              type="email"
              placeholder="you@example.com"
              error={errors.email?.message}
              {...register('email', { required: 'Email is required' })}
            />
            <Input
              label="Password"
              type="password"
              placeholder="••••••••"
              error={errors.password?.message}
              {...register('password', { required: 'Password is required' })}
            />
            {error && <Alert type="error" message={error} />}
            <button type="submit" className="btn-primary w-full py-3" disabled={loading}>
              {loading ? <><Spinner size="sm" /> Signing in…</> : 'Sign in'}
            </button>
          </form>

          <p className="text-center text-sm text-slate-400">
            No account?{' '}
            <Link to="/register" className="text-indigo-400 hover:text-indigo-300 font-medium">
              Create one
            </Link>
          </p>
        </div>
      </div>
    </div>
  )
}

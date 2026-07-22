/**
 * utils/api.js
 * Centralised Axios client with JWT Bearer injection and
 * automatic logout on 401.
 */
import axios from 'axios'
import { useAuthStore } from '../store/authStore'

const api = axios.create({
  baseURL: '/api/v1',
  headers: { 'Content-Type': 'application/json' },
  timeout: 30_000,
})

// Attach access token to every request
api.interceptors.request.use(config => {
  const token = useAuthStore.getState().accessToken
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

// Clear auth on 401
api.interceptors.response.use(
  res => res,
  err => {
    if (err.response?.status === 401) {
      useAuthStore.getState().logout()
    }
    return Promise.reject(err)
  }
)

export default api

// ── Auth ─────────────────────────────────────────────────────────────────────
export const authAPI = {
  register: (data) => api.post('/auth/register', data),
  login:    (data) => api.post('/auth/login', data),
  me:       ()     => api.get('/auth/me'),
}

// ── Loans ─────────────────────────────────────────────────────────────────────
export const loanAPI = {
  submit: (data)                   => api.post('/loans/', data),
  list:   (page = 1, pageSize = 10) =>
    api.get('/loans/', { params: { page, page_size: pageSize } }),
  detail: (id)                     => api.get(`/loans/${id}`),
}

// ── Metrics ────────────────────────────────────────────────────────────────────
export const metricsAPI = {
  live:              () => api.get('/metrics/live'),
  featureImportance: () => api.get('/metrics/feature-importance'),
}

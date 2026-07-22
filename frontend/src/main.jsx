import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import './index.css'

import LoginPage              from './pages/LoginPage'
import RegisterPage           from './pages/RegisterPage'
import DashboardLayout        from './pages/DashboardLayout'
import OverviewPage           from './pages/OverviewPage'
import ApplyPage              from './pages/ApplyPage'
import HistoryPage            from './pages/HistoryPage'
import ApplicationDetailPage  from './pages/ApplicationDetailPage'
import MetricsPage            from './pages/MetricsPage'

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <BrowserRouter>
      <Routes>
        <Route path="/"         element={<Navigate to="/login" replace />} />
        <Route path="/login"    element={<LoginPage />} />
        <Route path="/register" element={<RegisterPage />} />

        <Route path="/dashboard" element={<DashboardLayout />}>
          <Route index              element={<OverviewPage />} />
          <Route path="apply"       element={<ApplyPage />} />
          <Route path="history"     element={<HistoryPage />} />
          <Route path="history/:id" element={<ApplicationDetailPage />} />
          <Route path="metrics"     element={<MetricsPage />} />
        </Route>

        {/* Catch-all */}
        <Route path="*" element={<Navigate to="/login" replace />} />
      </Routes>
    </BrowserRouter>
  </StrictMode>
)

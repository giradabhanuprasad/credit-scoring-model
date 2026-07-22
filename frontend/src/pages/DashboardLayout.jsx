/**
 * pages/DashboardLayout.jsx
 * Persistent layout shell that wraps all authenticated dashboard pages.
 * Includes the sidebar and the scrollable main content area.
 */
import { Navigate, Outlet } from 'react-router-dom'
import Sidebar from '../components/dashboard/Sidebar'
import { useAuthStore } from '../store/authStore'

export default function DashboardLayout() {
  const { accessToken } = useAuthStore()

  // Guard: redirect unauthenticated users to login
  if (!accessToken) return <Navigate to="/login" replace />

  return (
    <div className="flex h-screen overflow-hidden bg-[#0a0f1e]">
      <Sidebar />
      <main className="flex-1 overflow-y-auto">
        <div className="max-w-5xl mx-auto px-6 py-8">
          <Outlet />
        </div>
      </main>
    </div>
  )
}

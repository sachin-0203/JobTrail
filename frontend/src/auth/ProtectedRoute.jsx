import { Navigate, Outlet } from 'react-router'
import { useAuth } from './AuthContext.jsx'

export default function ProtectedRoute() {
  const { user } = useAuth()
  return user ? <Outlet /> : <Navigate to="/login" replace />
}

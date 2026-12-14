import { useAuth } from '../auth/AuthContext.jsx'

export default function DashboardPage() {
  const { user } = useAuth()
  return <h1 className="text-2xl font-semibold break-words">Welcome, {user.name}</h1>
}

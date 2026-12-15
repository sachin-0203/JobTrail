import { Link } from 'react-router'
import { useAuth } from '../auth/AuthContext.jsx'
import AuthForm from '../components/AuthForm.jsx'

const fields = [
  { name: 'email', label: 'Email', type: 'email', autoComplete: 'email' },
  { name: 'password', label: 'Password', type: 'password', autoComplete: 'current-password' },
]

export default function LoginPage() {
  const { login, notice } = useAuth()
  return (
    <AuthForm
      title="Log in"
      fields={fields}
      submitLabel="Log in"
      onSubmit={login}
      notice={notice}
      footer={
        <>
          New here?{' '}
          <Link to="/register" className="font-medium text-indigo-600 underline">
            Create an account
          </Link>
        </>
      }
    />
  )
}

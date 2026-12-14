import { Link } from 'react-router'
import { useAuth } from '../auth/AuthContext.jsx'
import AuthForm from '../components/AuthForm.jsx'

const fields = [
  { name: 'name', label: 'Name', type: 'text', autoComplete: 'name' },
  { name: 'email', label: 'Email', type: 'email', autoComplete: 'email' },
  {
    name: 'password',
    label: 'Password',
    type: 'password',
    autoComplete: 'new-password',
    hint: 'At least 8 characters.',
  },
]

export default function RegisterPage() {
  const { register } = useAuth()
  return (
    <AuthForm
      title="Create your account"
      fields={fields}
      submitLabel="Create account"
      onSubmit={register}
      footer={
        <>
          Already have an account?{' '}
          <Link to="/login" className="font-medium text-indigo-600 underline">
            Log in
          </Link>
        </>
      }
    />
  )
}

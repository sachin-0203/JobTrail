import ChangePasswordForm from '../account/ChangePasswordForm.jsx'
import DeleteAccount from '../account/DeleteAccount.jsx'
import { useAuth } from '../auth/AuthContext.jsx'

function Section({ title, children }) {
  return (
    <section className="flex flex-col gap-4 rounded-xl border border-slate-200 bg-white p-4 sm:p-6">
      <h2 className="text-lg font-semibold">{title}</h2>
      {children}
    </section>
  )
}

export default function AccountPage() {
  const { user } = useAuth()
  return (
    <div className="flex w-full max-w-2xl flex-col gap-4">
      <h1 className="text-2xl font-semibold">Account</h1>
      <Section title="Your details">
        <dl className="grid gap-4 sm:grid-cols-2">
          <div className="min-w-0">
            <dt className="text-sm text-slate-600">Name</dt>
            <dd className="break-words">{user.name}</dd>
          </div>
          <div className="min-w-0">
            <dt className="text-sm text-slate-600">Email</dt>
            <dd className="break-words">{user.email}</dd>
          </div>
        </dl>
      </Section>
      <Section title="Change password">
        <ChangePasswordForm />
      </Section>
      <Section title="Privacy">
        <ul className="flex list-disc flex-col gap-2 pl-5 text-sm text-slate-700">
          <li>
            We store your name, your email, a protected form of your password, and the applications,
            companies and rounds you add.
          </li>
          <li>The text of a job post is stored only when you save the application.</li>
          <li>
            Pasted text and screenshots are sent to an AI provider to extract details. Screenshots
            are never stored here.
          </li>
          <li>We count how many extractions you run each day, to keep to the daily limit.</li>
          <li>Deleting your account deletes all of this from the app.</li>
        </ul>
      </Section>
      <Section title="Delete account">
        <DeleteAccount />
      </Section>
    </div>
  )
}

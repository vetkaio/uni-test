import {useState} from 'react'
import {Link} from 'react-router'
import {TextField} from '@/components/Field/TextField'
import {AuthForm} from '@/features/auth/AuthForm'
import {useAction} from '@/hooks/useAction'
import {useMe} from '@/hooks/useMe'
import {ru} from '@/texts/ru'

export const LoginPage = () => {
  const {signIn} = useMe()
  const {busy, run} = useAction()
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  return (
    <AuthForm
      title={ru.auth.loginTitle}
      lead={ru.auth.loginLead}
      submit={ru.auth.signIn}
      busy={busy}
      onSubmit={() => void run(() => signIn(email.trim(), password))}
      footer={
        <Link to="/register" className="text-body text-contrast underline underline-offset-4">
          {ru.auth.toRegister}
        </Link>
      }
    >
      <TextField label={ru.auth.email} type="email" value={email} onChange={setEmail} autoComplete="email" required />
      <TextField
        label={ru.auth.password}
        type="password"
        value={password}
        onChange={setPassword}
        autoComplete="current-password"
        required
      />
    </AuthForm>
  )
}

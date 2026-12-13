import {useState} from 'react'
import {Link} from 'react-router'
import {TextField} from '@/components/Field/TextField'
import {AuthForm} from '@/features/auth/AuthForm'
import {useAction} from '@/hooks/useAction'
import {useMe} from '@/hooks/useMe'
import {ru} from '@/texts/ru'

export const RegisterPage = () => {
  const {register} = useMe()
  const {busy, run} = useAction()
  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  return (
    <AuthForm
      title={ru.auth.registerTitle}
      lead={ru.auth.registerLead}
      submit={ru.auth.signUp}
      busy={busy}
      onSubmit={() => void run(() => register(email.trim(), password, name.trim()))}
      footer={
        <Link to="/login" className="text-body text-contrast underline underline-offset-4">
          {ru.auth.toLogin}
        </Link>
      }
    >
      <TextField label={ru.auth.name} value={name} onChange={setName} autoComplete="name" required />
      <TextField label={ru.auth.email} type="email" value={email} onChange={setEmail} autoComplete="email" required />
      <TextField
        label={ru.auth.password}
        type="password"
        value={password}
        onChange={setPassword}
        autoComplete="new-password"
        required
      />
    </AuthForm>
  )
}

import type {ReactNode} from 'react'
import {Button} from '@/components/Button/Button'
import {PageHead} from '@/components/PageHead/PageHead'

type AuthFormProps = {
  title: string
  lead: string
  submit: string
  busy: boolean
  onSubmit: () => void
  children: ReactNode
  footer: ReactNode
}

export const AuthForm = ({title, lead, submit, busy, onSubmit, children, footer}: AuthFormProps) => (
  <div className="flex w-full max-w-md flex-col gap-6">
    <PageHead title={title} lead={lead} />
    <form
      className="flex flex-col gap-4"
      onSubmit={(event) => {
        event.preventDefault()
        onSubmit()
      }}
    >
      {children}
      <Button label={submit} tone="orange" size="main" type="submit" busy={busy} wide />
    </form>
    {footer}
  </div>
)

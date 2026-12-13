import {useState} from 'react'
import {Button} from '@/components/Button/Button'
import {TextField} from '@/components/Field/TextField'
import {PageHead} from '@/components/PageHead/PageHead'
import {useAction} from '@/hooks/useAction'
import {useMe} from '@/hooks/useMe'
import {ru} from '@/texts/ru'

const t = ru.profile

export const PasswordPage = () => {
  const {changePassword} = useMe()
  const {busy, run} = useAction()
  const [current, setCurrent] = useState('')
  const [next, setNext] = useState('')
  return (
    <>
      <PageHead title={ru.nav.password} />
      <form
        className="flex max-w-xl flex-col gap-4"
        onSubmit={(event) => {
          event.preventDefault()
          void run(() => changePassword(current, next), t.changed).then((done) => {
            if (!done) return
            setCurrent('')
            setNext('')
          })
        }}
      >
        <TextField
          label={t.current}
          type="password"
          value={current}
          onChange={setCurrent}
          autoComplete="current-password"
          required
        />
        <TextField
          label={t.next}
          type="password"
          value={next}
          onChange={setNext}
          autoComplete="new-password"
          required
        />
        <div>
          <Button label={t.change} tone="contrast" type="submit" busy={busy} />
        </div>
      </form>
    </>
  )
}

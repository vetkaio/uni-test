import {useState} from 'react'
import {useUser} from '@/app/userContext'
import {Button} from '@/components/Button/Button'
import {TextField} from '@/components/Field/TextField'
import {PageHead} from '@/components/PageHead/PageHead'
import {Section} from '@/components/Section/Section'
import {useAction} from '@/hooks/useAction'
import {useMe} from '@/hooks/useMe'
import {formatMoment} from '@/lib/format'
import {ru} from '@/texts/ru'

const t = ru.profile

export const ProfilePage = () => {
  const user = useUser()
  const {rename} = useMe()
  const {busy, run} = useAction()
  const [name, setName] = useState(user.name)
  const facts: readonly [string, string][] = [
    [t.email, user.email],
    [t.role, ru.roles[user.role]],
    [t.created, formatMoment(user.created_at)],
  ]
  return (
    <>
      <PageHead title={ru.nav.profile} lead={user.name} />
      <Section title={t.data}>
        <ul className="tablet:grid-cols-3 grid grid-cols-1 gap-2">
          {facts.map(([label, value]) => (
            <li key={label} className="bg-plate flex min-w-0 flex-col gap-1 p-4">
              <span className="text-label text-contrast-60">{label}</span>
              <span className="text-body break-words">{value}</span>
            </li>
          ))}
        </ul>
      </Section>
      <Section title={t.rename}>
        <form
          className="flex max-w-xl flex-col gap-4"
          onSubmit={(event) => {
            event.preventDefault()
            void run(() => rename(name.trim()), t.renamed)
          }}
        >
          <TextField label={t.name} value={name} onChange={setName} required />
          <div>
            <Button label={ru.common.save} tone="contrast" type="submit" busy={busy} />
          </div>
        </form>
      </Section>
    </>
  )
}

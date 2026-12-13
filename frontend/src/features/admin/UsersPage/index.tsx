import {useState} from 'react'
import {useUser} from '@/app/userContext'
import {Button} from '@/components/Button/Button'
import {SelectField} from '@/components/Field/SelectField'
import {TextField} from '@/components/Field/TextField'
import {LoadError, Loading} from '@/components/LoadState/LoadState'
import {PageHead} from '@/components/PageHead/PageHead'
import {TableBox, TD, TH} from '@/components/TableBox/TableBox'
import {ToggleSwitch} from '@/components/ToggleSwitch/ToggleSwitch'
import {useAction} from '@/hooks/useAction'
import {useUsers} from '@/hooks/useUsers'
import type {Role} from '@/lib/api/types'
import {ru} from '@/texts/ru'

const ROLES: readonly {value: Role; label: string}[] = [
  {value: 'admin', label: ru.roles.admin},
  {value: 'manager', label: ru.roles.manager},
  {value: 'waiter', label: ru.roles.waiter},
]

export const UsersPage = () => {
  const me = useUser()
  const {users, error, retry, addUser, updateUser} = useUsers()
  const {busy, run} = useAction()
  const [form, setForm] = useState({name: '', email: '', password: '', role: 'waiter' as Role})
  const t = ru.users
  return (
    <>
      <PageHead title={ru.nav.users} />
      <form
        className="bg-plate tablet:grid-cols-2 wide:grid-cols-5 grid grid-cols-1 items-end gap-3 p-4"
        onSubmit={(event) => {
          event.preventDefault()
          void run(() => addUser(form), t.added).then((done) => {
            if (done) setForm({name: '', email: '', password: '', role: 'waiter'})
          })
        }}
      >
        <TextField
          label={t.name}
          value={form.name}
          onChange={(name) => {
            setForm({...form, name})
          }}
          required
        />
        <TextField
          label={t.email}
          type="email"
          value={form.email}
          onChange={(email) => {
            setForm({...form, email})
          }}
          required
        />
        <TextField
          label={t.password}
          type="password"
          value={form.password}
          onChange={(password) => {
            setForm({...form, password})
          }}
          required
        />
        <SelectField
          label={t.role}
          value={form.role}
          options={ROLES}
          onChange={(role) => {
            setForm({...form, role})
          }}
        />
        <Button label={t.add} tone="contrast" type="submit" busy={busy} />
      </form>
      {error === undefined ? null : <LoadError error={error} onRetry={retry} />}
      {users === undefined ? (
        error === undefined ? (
          <Loading />
        ) : null
      ) : (
        <TableBox label={ru.nav.users}>
          <thead>
            <tr>
              <th className={TH}>{t.name}</th>
              <th className={TH}>{t.email}</th>
              <th className={TH}>{t.role}</th>
              <th className={TH}>{t.active}</th>
            </tr>
          </thead>
          <tbody>
            {users.map((user) => (
              <tr key={user.id}>
                <td className={TD}>{user.id === me.id ? `${user.name} (${t.you})` : user.name}</td>
                <td className={TD}>{user.email}</td>
                <td className={`${TD} min-w-44`}>
                  <select
                    aria-label={t.roleOf(user.name)}
                    value={user.role}
                    disabled={user.id === me.id}
                    onChange={(event) => {
                      const role = ROLES.find((entry) => entry.value === event.target.value)?.value
                      if (role !== undefined) void run(() => updateUser(user.id, {role}), t.saved)
                    }}
                    className="bg-chip text-control min-h-10 px-3"
                  >
                    {ROLES.map((entry) => (
                      <option key={entry.value} value={entry.value}>
                        {entry.label}
                      </option>
                    ))}
                  </select>
                </td>
                <td className={TD}>
                  <ToggleSwitch
                    label={t.switchActive(user.name)}
                    on={user.is_active}
                    disabled={user.id === me.id}
                    onChange={(on) => void run(() => updateUser(user.id, {is_active: on}), t.saved)}
                  />
                </td>
              </tr>
            ))}
          </tbody>
        </TableBox>
      )}
    </>
  )
}

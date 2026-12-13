import {useState} from 'react'
import {Button} from '@/components/Button/Button'
import {SelectField} from '@/components/Field/SelectField'
import {TextField} from '@/components/Field/TextField'
import {ToggleSwitch} from '@/components/ToggleSwitch/ToggleSwitch'
import {useAction} from '@/hooks/useAction'
import type {ItemPatch} from '@/hooks/useMenu'
import {useMoney} from '@/hooks/useMoney'
import type {Category, MenuItem} from '@/lib/api/types'
import {minorToInput, parseMoney} from '@/lib/format'
import {ru} from '@/texts/ru'

type ItemEditorProps = {item: MenuItem; categories: readonly Category[]; onSave: (patch: ItemPatch) => Promise<void>}

export const ItemEditor = ({item, categories, onSave}: ItemEditorProps) => {
  const {digits, sign} = useMoney()
  const [name, setName] = useState(item.name)
  const [price, setPrice] = useState(minorToInput(item.price_cents, digits))
  const [category, setCategory] = useState(String(item.category_id))
  const [active, setActive] = useState(item.is_active)
  const [wrong, setWrong] = useState(false)
  const {busy, run} = useAction()
  return (
    <form
      className="flex max-w-xl flex-col gap-4"
      onSubmit={(event) => {
        event.preventDefault()
        const cents = parseMoney(price, digits)
        setWrong(cents === null)
        if (cents === null) return
        void run(
          () => onSave({name: name.trim(), price_cents: cents, category_id: Number(category), is_active: active}),
          ru.menu.itemSaved,
        )
      }}
    >
      <TextField label={ru.menu.itemName} value={name} onChange={setName} required />
      <TextField
        label={ru.menu.price}
        value={price}
        onChange={setPrice}
        inputMode="decimal"
        suffix={sign}
        error={wrong ? ru.menu.priceWrong : undefined}
        required
      />
      <SelectField
        label={ru.menu.category}
        value={category}
        options={categories.map((entry) => ({value: String(entry.id), label: entry.name}))}
        onChange={setCategory}
      />
      <div className="bg-plate flex min-h-14 items-center justify-between gap-4 px-4">
        <span className="text-row-title">{ru.menu.active}</span>
        <ToggleSwitch label={ru.menu.active} on={active} onChange={setActive} />
      </div>
      <div>
        <Button label={ru.common.save} tone="orange" type="submit" busy={busy} />
      </div>
    </form>
  )
}

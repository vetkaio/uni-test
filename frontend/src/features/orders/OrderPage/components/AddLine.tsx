import {useState} from 'react'
import {Button} from '@/components/Button/Button'
import {SelectField} from '@/components/Field/SelectField'
import {TextField} from '@/components/Field/TextField'
import {parseTable} from '@/features/orders/NewOrderPage/logic/draft'
import {useAction} from '@/hooks/useAction'
import type {Category} from '@/lib/api/types'
import {ru} from '@/texts/ru'

type AddLineProps = {categories: readonly Category[]; onAdd: (itemId: number, qty: number) => Promise<void>}

export const AddLine = ({categories, onAdd}: AddLineProps) => {
  const [item, setItem] = useState('')
  const [qty, setQty] = useState('1')
  const {busy, run} = useAction()
  const count = parseTable(qty)
  const options = categories.flatMap((category) =>
    category.items
      .filter((entry) => entry.is_active)
      .map((entry) => ({value: String(entry.id), label: `${category.name} · ${entry.name}`})),
  )
  return (
    <form
      className="bg-plate tablet:grid-cols-[1fr_7rem_auto] grid grid-cols-1 items-end gap-3 p-4"
      onSubmit={(event) => {
        event.preventDefault()
        if (item === '' || count === null) return
        void run(() => onAdd(Number(item), count), ru.orders.lineAdded)
      }}
    >
      <SelectField
        label={ru.orders.dish}
        value={item}
        placeholder={ru.orders.pickDish}
        options={options}
        onChange={setItem}
      />
      <TextField label={ru.orders.qty} value={qty} onChange={setQty} inputMode="numeric" />
      <Button
        label={ru.orders.addDish}
        tone="contrast"
        type="submit"
        busy={busy}
        disabled={item === '' || count === null}
      />
    </form>
  )
}

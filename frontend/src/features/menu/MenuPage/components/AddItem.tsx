import {useState} from 'react'
import {Button} from '@/components/Button/Button'
import {SelectField} from '@/components/Field/SelectField'
import {TextField} from '@/components/Field/TextField'
import {useAction} from '@/hooks/useAction'
import {useMoney} from '@/hooks/useMoney'
import type {Category} from '@/lib/api/types'
import {parseMoney} from '@/lib/format'
import {ru} from '@/texts/ru'

type AddItemProps = {
  categories: readonly Category[]
  onAdd: (input: {category_id: number; name: string; price_cents: number}) => Promise<void>
}

export const AddItem = ({categories, onAdd}: AddItemProps) => {
  const {digits, sign} = useMoney()
  const [category, setCategory] = useState('')
  const [name, setName] = useState('')
  const [price, setPrice] = useState('')
  const [wrong, setWrong] = useState(false)
  const {busy, run} = useAction()
  return (
    <form
      className="bg-plate tablet:grid-cols-[1fr_1fr_10rem_auto] grid grid-cols-1 items-end gap-3 p-4"
      onSubmit={(event) => {
        event.preventDefault()
        const cents = parseMoney(price, digits)
        setWrong(cents === null)
        if (cents === null || category === '') return
        void run(
          () => onAdd({category_id: Number(category), name: name.trim(), price_cents: cents}),
          ru.menu.itemAdded,
        ).then((done) => {
          if (!done) return
          setName('')
          setPrice('')
        })
      }}
    >
      <SelectField
        label={ru.menu.category}
        value={category}
        placeholder={ru.menu.category}
        options={categories.map((entry) => ({value: String(entry.id), label: entry.name}))}
        onChange={setCategory}
      />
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
      <Button label={ru.menu.addItem} tone="contrast" type="submit" busy={busy} disabled={category === ''} />
    </form>
  )
}

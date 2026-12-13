import {useState} from 'react'
import {Button} from '@/components/Button/Button'
import {TextField} from '@/components/Field/TextField'
import {useAction} from '@/hooks/useAction'
import {ru} from '@/texts/ru'

export const AddCategory = ({onAdd}: {onAdd: (name: string) => Promise<void>}) => {
  const [name, setName] = useState('')
  const {busy, run} = useAction()
  return (
    <form
      className="bg-plate tablet:flex-row tablet:items-end flex flex-col gap-3 p-4"
      onSubmit={(event) => {
        event.preventDefault()
        void run(() => onAdd(name.trim()), ru.menu.categoryAdded).then((done) => {
          if (done) setName('')
        })
      }}
    >
      <div className="flex-1">
        <TextField label={ru.menu.categoryName} value={name} onChange={setName} required />
      </div>
      <Button label={ru.menu.addCategory} tone="contrast" type="submit" busy={busy} />
    </form>
  )
}

import {Plus} from 'lucide-react'
import {Section} from '@/components/Section/Section'
import type {Category, MenuItem} from '@/lib/api/types'
import {ru} from '@/texts/ru'

type MenuPickerProps = {
  categories: readonly Category[]
  money: (minor: number) => string
  onAdd: (item: MenuItem) => void
}

export const MenuPicker = ({categories, money, onAdd}: MenuPickerProps) => (
  <Section title={ru.draft.menu}>
    <div className="flex flex-col gap-6">
      {categories.map((category) => {
        const items = category.items.filter((item) => item.is_active)
        if (items.length === 0) return null
        return (
          <div key={category.id} className="flex flex-col gap-2">
            <h3 className="text-label text-contrast-60">{category.name}</h3>
            <ul className="tablet:grid-cols-2 grid grid-cols-1 gap-2">
              {items.map((item) => (
                <li key={item.id}>
                  <button
                    type="button"
                    aria-label={ru.draft.more(item.name)}
                    onClick={() => {
                      onAdd(item)
                    }}
                    className="bg-plate hover:bg-chip flex min-h-14 w-full items-center gap-3 px-4 text-left"
                  >
                    <span className="text-row-title min-w-0 flex-1">{item.name}</span>
                    <span className="text-row-small tabular-nums">{money(item.price_cents)}</span>
                    <Plus aria-hidden size={18} className="text-orange flex-none" />
                  </button>
                </li>
              ))}
            </ul>
          </div>
        )
      })}
    </div>
  </Section>
)

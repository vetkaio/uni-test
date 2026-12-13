import {Link} from 'react-router'
import {Empty} from '@/components/LoadState/LoadState'
import {Section} from '@/components/Section/Section'
import {ToggleSwitch} from '@/components/ToggleSwitch/ToggleSwitch'
import type {Category} from '@/lib/api/types'
import {cn} from '@/lib/cn'
import {ru} from '@/texts/ru'

type CategoryBlockProps = {
  category: Category
  money: (minor: number) => string
  onSwitch?: (id: number, on: boolean) => void
}

export const CategoryBlock = ({category, money, onSwitch}: CategoryBlockProps) => (
  <Section title={category.name}>
    {category.items.length === 0 ? (
      <Empty text={ru.menu.noItems} />
    ) : (
      <ul className="border-hairline border-t">
        {category.items.map((item) => (
          <li key={item.id} className="border-hairline flex min-h-14 items-center gap-4 border-b">
            <Link
              to={`/menu/${item.id}`}
              className={cn(
                'text-row-title min-w-0 flex-1 truncate hover:underline',
                !item.is_active && 'text-contrast-60',
              )}
            >
              {item.name}
              {item.is_active ? null : <span className="text-caption ml-2">{ru.menu.inactive}</span>}
            </Link>
            <span className="text-row-small flex-none tabular-nums">{money(item.price_cents)}</span>
            {onSwitch === undefined ? null : (
              <ToggleSwitch
                label={ru.menu.switchOn(item.name)}
                on={item.is_active}
                onChange={(on) => {
                  onSwitch(item.id, on)
                }}
              />
            )}
          </li>
        ))}
      </ul>
    )}
  </Section>
)

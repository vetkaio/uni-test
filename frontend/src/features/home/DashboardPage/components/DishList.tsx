import {Link} from 'react-router'
import type {DishQty} from '@/lib/api/types'
import {ru} from '@/texts/ru'

export const DishList = ({dishes}: {dishes: readonly DishQty[]}) => (
  <ol className="border-hairline border-t">
    {dishes.map((dish) => (
      <li key={dish.item_id} className="border-hairline flex min-h-14 items-center justify-between gap-4 border-b">
        <Link to={`/menu/${dish.item_id}`} className="text-row-title min-w-0 truncate hover:underline">
          {dish.name}
        </Link>
        <span className="text-row-small text-contrast-60 flex-none tabular-nums">{ru.home.portions(dish.qty)}</span>
      </li>
    ))}
  </ol>
)

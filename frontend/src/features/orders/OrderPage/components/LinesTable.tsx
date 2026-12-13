import {Trash2} from 'lucide-react'
import {Button} from '@/components/Button/Button'
import {TableBox, TD, TD_NUM, TH, TH_NUM} from '@/components/TableBox/TableBox'
import type {Order} from '@/lib/api/types'
import {ru} from '@/texts/ru'

type LinesTableProps = {
  order: Order
  money: (minor: number) => string
  busy: boolean
  onRemove?: (lineId: number) => void
}

export const LinesTable = ({order, money, busy, onRemove}: LinesTableProps) => (
  <TableBox label={ru.orders.lines}>
    <thead>
      <tr>
        <th className={TH}>{ru.orders.dish}</th>
        <th className={TH_NUM}>{ru.orders.qty}</th>
        <th className={TH_NUM}>{ru.orders.price}</th>
        <th className={TH_NUM}>{ru.orders.amount}</th>
        {onRemove === undefined ? null : <th className={TH} aria-label={ru.common.remove} />}
      </tr>
    </thead>
    <tbody>
      {order.lines.map((line) => (
        <tr key={line.id}>
          <td className={TD}>{line.name}</td>
          <td className={TD_NUM}>{line.qty}</td>
          <td className={TD_NUM}>{money(line.unit_price_cents)}</td>
          <td className={TD_NUM}>{money(line.amount_cents)}</td>
          {onRemove === undefined ? null : (
            <td className={`${TD} w-12`}>
              <Button
                label={ru.orders.removeLine(line.name)}
                icon={Trash2}
                iconOnly
                size="small"
                busy={busy}
                onClick={() => {
                  onRemove(line.id)
                }}
              />
            </td>
          )}
        </tr>
      ))}
      <tr>
        <td className={`${TD} text-row-title`} colSpan={3}>
          {ru.draft.total}
        </td>
        <td className={`${TD_NUM} text-row-title`}>{money(order.total_cents)}</td>
        {onRemove === undefined ? null : <td className={TD} />}
      </tr>
    </tbody>
  </TableBox>
)

import {PlusCircle} from 'lucide-react'
import {Link, useSearchParams} from 'react-router'
import {Button} from '@/components/Button/Button'
import {TextField} from '@/components/Field/TextField'
import {Empty, LoadError, Loading} from '@/components/LoadState/LoadState'
import {PageHead} from '@/components/PageHead/PageHead'
import {Segmented} from '@/components/Segmented/Segmented'
import {TableBox, TD, TD_NUM, TH, TH_NUM} from '@/components/TableBox/TableBox'
import {useMoney} from '@/hooks/useMoney'
import {useOrders} from '@/hooks/useOrders'
import type {OrderStatus} from '@/lib/api/types'
import {isDay, todayLocal} from '@/lib/dates'
import {formatTime} from '@/lib/format'
import {ru} from '@/texts/ru'

const STATUSES: readonly {value: OrderStatus; label: string}[] = [
  {value: 'open', label: ru.orders.open},
  {value: 'closed', label: ru.orders.closed},
  {value: 'cancelled', label: ru.orders.cancelled},
]

export const OrdersPage = () => {
  const [params, setParams] = useSearchParams()
  const dayParam = params.get('day')
  const day = dayParam !== null && isDay(dayParam) ? dayParam : todayLocal()
  const status = STATUSES.find((entry) => entry.value === params.get('status'))?.value ?? 'open'
  const {orders, error, retry} = useOrders(day, status)
  const {money} = useMoney()
  const set = (next: {day?: string; status?: OrderStatus}) => {
    setParams({day: next.day ?? day, status: next.status ?? status}, {replace: true})
  }
  return (
    <>
      <PageHead
        title={ru.nav.orders}
        actions={<Button label={ru.orders.create} tone="orange" icon={PlusCircle} to="/orders/new" />}
      />
      <div className="tablet:flex-row tablet:items-end flex flex-col gap-4">
        <div className="tablet:w-56">
          <TextField
            label={ru.orders.day}
            type="date"
            value={day}
            onChange={(value) => {
              if (isDay(value)) set({day: value})
            }}
          />
        </div>
        <Segmented
          label={ru.nav.orders}
          options={STATUSES}
          value={status}
          onChange={(value) => {
            set({status: value})
          }}
        />
      </div>
      {error === undefined ? null : <LoadError error={error} onRetry={retry} />}
      {orders === undefined ? (
        error === undefined ? (
          <Loading />
        ) : null
      ) : orders.length === 0 ? (
        <Empty text={ru.orders.empty} />
      ) : (
        <TableBox label={ru.nav.orders}>
          <thead>
            <tr>
              <th className={TH}>№</th>
              <th className={TH}>{ru.orders.table}</th>
              <th className={TH}>{ru.orders.waiter}</th>
              <th className={TH_NUM}>{ru.orders.total}</th>
              <th className={TH_NUM}>{ru.orders.time}</th>
            </tr>
          </thead>
          <tbody>
            {orders.map((order) => (
              <tr key={order.id} className="hover:bg-chip">
                <td className={TD}>
                  <Link to={`/orders/${order.id}`} className="underline underline-offset-4">
                    {ru.nav.order(String(order.id))}
                  </Link>
                </td>
                <td className={TD}>
                  {order.channel === 'takeaway' || order.table_no === null
                    ? ru.orders.takeaway
                    : ru.orders.tableNo(order.table_no)}
                </td>
                <td className={TD}>{order.waiter.name}</td>
                <td className={TD_NUM}>{money(order.total_cents)}</td>
                <td className={TD_NUM}>{formatTime(order.opened_at)}</td>
              </tr>
            ))}
          </tbody>
        </TableBox>
      )}
    </>
  )
}

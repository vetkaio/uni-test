import {PlusCircle} from 'lucide-react'
import {Link} from 'react-router'
import {Button} from '@/components/Button/Button'
import {Empty, LoadError, Loading} from '@/components/LoadState/LoadState'
import {PageHead} from '@/components/PageHead/PageHead'
import {TableBox, TD, TD_NUM, TH, TH_NUM} from '@/components/TableBox/TableBox'
import {useMoney} from '@/hooks/useMoney'
import {useMyOrders} from '@/hooks/useOrders'
import {formatMoment} from '@/lib/format'
import {ru} from '@/texts/ru'

const t = ru.profile

export const MyOrdersPage = () => {
  const {orders, limit, error, retry} = useMyOrders()
  const {money} = useMoney()
  return (
    <>
      <PageHead
        title={ru.nav.myOrders}
        lead={limit === undefined ? undefined : t.ordersLead(limit)}
        actions={<Button label={ru.orders.create} tone="orange" icon={PlusCircle} to="/orders/new" />}
      />
      {error === undefined ? null : <LoadError error={error} onRetry={retry} />}
      {orders === undefined ? (
        error === undefined ? (
          <Loading />
        ) : null
      ) : orders.length === 0 ? (
        <Empty text={t.ordersEmpty} />
      ) : (
        <TableBox label={ru.nav.myOrders}>
          <thead>
            <tr>
              <th className={TH}>№</th>
              <th className={TH}>{ru.orders.table}</th>
              <th className={TH}>{t.orderStatus}</th>
              <th className={TH_NUM}>{ru.orders.total}</th>
              <th className={TH_NUM}>{t.orderOpened}</th>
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
                <td className={TD}>{ru.orders.statuses[order.status]}</td>
                <td className={TD_NUM}>{money(order.total_cents)}</td>
                <td className={TD_NUM}>{formatMoment(order.opened_at)}</td>
              </tr>
            ))}
          </tbody>
        </TableBox>
      )}
    </>
  )
}

import {Ban, Banknote, CreditCard} from 'lucide-react'
import {useParams} from 'react-router'
import {canManage, viewerOf} from '@/app/roles'
import {useUser} from '@/app/userContext'
import {Button} from '@/components/Button/Button'
import {Empty, LoadError, Loading} from '@/components/LoadState/LoadState'
import {PageHead} from '@/components/PageHead/PageHead'
import {AddLine} from '@/features/orders/OrderPage/components/AddLine'
import {LinesTable} from '@/features/orders/OrderPage/components/LinesTable'
import {useAction} from '@/hooks/useAction'
import {useMenu} from '@/hooks/useMenu'
import {useMoney} from '@/hooks/useMoney'
import {useOrder} from '@/hooks/useOrder'
import {formatMoment} from '@/lib/format'
import {ru} from '@/texts/ru'

export const OrderPage = () => {
  const id = Number(useParams().id)
  const manage = canManage(viewerOf(useUser()))
  const {order, error, retry, addLine, removeLine, close, cancel} = useOrder(id)
  const menu = useMenu()
  const {money} = useMoney()
  const {busy, run} = useAction()
  if (error !== undefined) return <LoadError error={error} onRetry={retry} />
  if (order === undefined) return <Loading />
  const open = order.status === 'open'
  const where =
    order.channel === 'takeaway' || order.table_no === null ? ru.orders.takeaway : ru.orders.tableNo(order.table_no)
  const facts = [
    `${ru.orders.statuses[order.status]} · ${where}`,
    `${ru.orders.waiter}: ${order.waiter.name}`,
    `${ru.orders.opened}: ${formatMoment(order.opened_at)}`,
    ...(order.closed_at === null ? [] : [`${ru.orders.closedAt}: ${formatMoment(order.closed_at)}`]),
    ...(order.payment_method === null ? [] : [`${ru.orders.paid}: ${ru.orders.payment[order.payment_method]}`]),
  ]
  return (
    <>
      <PageHead title={ru.nav.order(String(order.id))} />
      <ul className="text-body text-contrast-60 flex flex-wrap gap-x-6 gap-y-1">
        {facts.map((fact) => (
          <li key={fact}>{fact}</li>
        ))}
      </ul>
      {order.lines.length === 0 ? (
        <Empty text={ru.orders.noLines} />
      ) : (
        <LinesTable
          order={order}
          money={money}
          busy={busy}
          onRemove={open ? (lineId) => void run(() => removeLine(lineId), ru.orders.lineRemoved) : undefined}
        />
      )}
      {open ? (
        <>
          {menu.error === undefined ? null : <LoadError error={menu.error} onRetry={menu.retry} />}
          {menu.categories === undefined ? null : <AddLine categories={menu.categories} onAdd={addLine} />}
          <div className="flex flex-wrap gap-2">
            <Button
              label={ru.orders.closeCash}
              tone="positive"
              icon={Banknote}
              busy={busy}
              disabled={order.lines.length === 0}
              onClick={() => void run(() => close('cash'), ru.orders.closedDone)}
            />
            <Button
              label={ru.orders.closeCard}
              tone="positive"
              icon={CreditCard}
              busy={busy}
              disabled={order.lines.length === 0}
              onClick={() => void run(() => close('card'), ru.orders.closedDone)}
            />
            {manage ? (
              <Button
                label={ru.orders.cancelOrder}
                tone="danger"
                icon={Ban}
                busy={busy}
                onClick={() => {
                  if (window.confirm(ru.orders.cancelAsk)) void run(cancel, ru.orders.cancelledDone)
                }}
              />
            ) : null}
          </div>
        </>
      ) : null}
    </>
  )
}

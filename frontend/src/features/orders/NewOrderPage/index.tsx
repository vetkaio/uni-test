import {useState} from 'react'
import {useNavigate} from 'react-router'
import {Button} from '@/components/Button/Button'
import {TextField} from '@/components/Field/TextField'
import {LoadError, Loading} from '@/components/LoadState/LoadState'
import {PageHead} from '@/components/PageHead/PageHead'
import {Section} from '@/components/Section/Section'
import {Segmented} from '@/components/Segmented/Segmented'
import {DraftLines} from '@/features/orders/NewOrderPage/components/DraftLines'
import {MenuPicker} from '@/features/orders/NewOrderPage/components/MenuPicker'
import {addOne, parseTable, removeOne, type DraftLine} from '@/features/orders/NewOrderPage/logic/draft'
import {useAction} from '@/hooks/useAction'
import {useMenu} from '@/hooks/useMenu'
import {useMoney} from '@/hooks/useMoney'
import {useCreateOrder} from '@/hooks/useOrders'
import type {OrderChannel} from '@/lib/api/types'
import {ru} from '@/texts/ru'

const CHANNELS: readonly {value: OrderChannel; label: string}[] = [
  {value: 'hall', label: ru.draft.hall},
  {value: 'takeaway', label: ru.draft.takeaway},
]

export const NewOrderPage = () => {
  const {categories, error, retry} = useMenu()
  const {money} = useMoney()
  const create = useCreateOrder()
  const navigate = useNavigate()
  const {busy, run} = useAction()
  const [channel, setChannel] = useState<OrderChannel>('hall')
  const [table, setTable] = useState('')
  const [tableWrong, setTableWrong] = useState(false)
  const [lines, setLines] = useState<DraftLine[]>([])
  const save = () => {
    const tableNo = channel === 'hall' ? parseTable(table) : null
    setTableWrong(channel === 'hall' && tableNo === null)
    if (channel === 'hall' && tableNo === null) return
    void run(async () => {
      const order = await create({
        table_no: tableNo,
        channel,
        lines: lines.map((line) => ({item_id: line.item_id, qty: line.qty})),
      })
      await navigate(`/orders/${order.id}`)
    }, ru.draft.saved)
  }
  return (
    <>
      <PageHead title={ru.nav.newOrder} />
      <div className="desktop:grid-cols-[minmax(0,1fr)_24rem] grid grid-cols-1 items-start gap-8">
        <div className="desktop:order-last bg-plate desktop:sticky desktop:top-24 flex flex-col gap-4 p-4">
          <Segmented label={ru.draft.where} options={CHANNELS} value={channel} onChange={setChannel} />
          {channel === 'hall' ? (
            <TextField
              label={ru.draft.tableNo}
              value={table}
              onChange={setTable}
              inputMode="numeric"
              hint={ru.draft.tableHint}
              error={tableWrong ? ru.draft.tableWrong : undefined}
            />
          ) : null}
          <Section title={ru.draft.order}>
            <DraftLines
              lines={lines}
              money={money}
              onMore={(line) => {
                setLines((current) => addOne(current, line))
              }}
              onLess={(line) => {
                setLines((current) => removeOne(current, line.item_id))
              }}
            />
          </Section>
          <Button
            label={ru.draft.save}
            tone="orange"
            size="main"
            wide
            busy={busy}
            disabled={lines.length === 0}
            onClick={save}
          />
        </div>
        <div className="min-w-0">
          {error === undefined ? null : <LoadError error={error} onRetry={retry} />}
          {categories === undefined ? (
            error === undefined ? (
              <Loading />
            ) : null
          ) : (
            <MenuPicker
              categories={categories}
              money={money}
              onAdd={(item) => {
                setLines((current) =>
                  addOne(current, {item_id: item.id, name: item.name, price_cents: item.price_cents}),
                )
              }}
            />
          )}
        </div>
      </div>
    </>
  )
}

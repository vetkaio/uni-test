import {TableBox, TD, TD_NUM, TH, TH_NUM} from '@/components/TableBox/TableBox'
import {changeShare} from '@/features/forecast/ForecastPage/logic/series'
import type {ForecastOverviewItem} from '@/lib/api/types'
import {cn} from '@/lib/cn'
import {formatCount, formatPercent} from '@/lib/format'
import {ru} from '@/texts/ru'

type OverviewTableProps = {items: readonly ForecastOverviewItem[]; picked: number | null; onPick: (id: number) => void}

export const OverviewTable = ({items, picked, onPick}: OverviewTableProps) => (
  <TableBox label={ru.nav.forecast}>
    <thead>
      <tr>
        <th className={TH}>{ru.forecast.dish}</th>
        <th className={TH}>{ru.forecast.category}</th>
        <th className={TH_NUM}>{ru.forecast.lastWeek}</th>
        <th className={TH_NUM}>{ru.forecast.next}</th>
        <th className={TH_NUM}>{ru.forecast.change}</th>
      </tr>
    </thead>
    <tbody>
      {items.map((item) => {
        const share = changeShare(item.last_week_qty, item.forecast_qty)
        return (
          <tr key={item.item_id} className={cn(item.item_id === picked && 'bg-chip')}>
            <td className={TD}>
              <button
                type="button"
                aria-label={ru.forecast.pick(item.name)}
                aria-pressed={item.item_id === picked}
                onClick={() => {
                  onPick(item.item_id)
                }}
                className="text-left underline-offset-4 hover:underline"
              >
                {item.name}
              </button>
            </td>
            <td className={TD}>{item.category}</td>
            <td className={TD_NUM}>{formatCount(item.last_week_qty)}</td>
            <td className={TD_NUM}>{formatCount(item.forecast_qty)}</td>
            <td className={TD_NUM}>{share === null ? '—' : `${share > 0 ? '+' : ''}${formatPercent(share)}`}</td>
          </tr>
        )
      })}
    </tbody>
  </TableBox>
)

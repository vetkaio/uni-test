import {TableBox, TD, TD_NUM, TH, TH_NUM} from '@/components/TableBox/TableBox'
import type {ReportSummary} from '@/lib/api/types'
import {formatCount} from '@/lib/format'
import {ru} from '@/texts/ru'

type Row = {key: number; name: string; revenue_cents: number; qty: number}

export const ReportTable = ({
  label,
  head,
  rows,
  money,
}: {
  label: string
  head: string
  rows: readonly Row[]
  money: (m: number) => string
}) => (
  <TableBox label={label}>
    <thead>
      <tr>
        <th className={TH}>{head}</th>
        <th className={TH_NUM}>{ru.reports.qty}</th>
        <th className={TH_NUM}>{ru.reports.revenue}</th>
      </tr>
    </thead>
    <tbody>
      {rows.map((row) => (
        <tr key={row.key}>
          <td className={TD}>{row.name}</td>
          <td className={TD_NUM}>{formatCount(row.qty)}</td>
          <td className={TD_NUM}>{money(row.revenue_cents)}</td>
        </tr>
      ))}
    </tbody>
  </TableBox>
)

export const categoryRows = (report: ReportSummary): Row[] =>
  report.categories.map((entry) => ({
    key: entry.category_id,
    name: entry.name,
    revenue_cents: entry.revenue_cents,
    qty: entry.qty,
  }))

export const itemRows = (report: ReportSummary): Row[] =>
  report.items.map((entry) => ({
    key: entry.item_id,
    name: entry.name,
    revenue_cents: entry.revenue_cents,
    qty: entry.qty,
  }))

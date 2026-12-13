import {useState} from 'react'
import {usePassport} from '@/app/userContext'
import {Callout} from '@/components/Callout/Callout'
import {TextField} from '@/components/Field/TextField'
import {Kpi} from '@/components/Kpi/Kpi'
import {LoadError, Loading} from '@/components/LoadState/LoadState'
import {PageHead} from '@/components/PageHead/PageHead'
import {TableBox, TD, TD_NUM, TH, TH_NUM} from '@/components/TableBox/TableBox'
import {presetRange, validRange} from '@/features/reports/ReportsPage/logic/presets'
import {useMoney} from '@/hooks/useMoney'
import {useTeam} from '@/hooks/useTeam'
import {formatCount} from '@/lib/format'
import {ru} from '@/texts/ru'

const t = ru.team

export const TeamPage = () => {
  const passport = usePassport()
  const {money} = useMoney()
  const [range, setRange] = useState(presetRange('month', passport.to))
  const valid = validRange(range.from, range.to)
  const {team, error, retry} = useTeam(valid ? range : null)
  return (
    <>
      <PageHead title={ru.nav.team} lead={valid ? t.lead(ru.reports.range(range.from, range.to)) : undefined} />
      <div className="flex flex-col gap-4">
        <div className="tablet:grid-cols-2 grid max-w-xl grid-cols-1 gap-3">
          <TextField
            label={ru.reports.from}
            type="date"
            value={range.from}
            onChange={(from) => {
              setRange({...range, from})
            }}
          />
          <TextField
            label={ru.reports.to}
            type="date"
            value={range.to}
            onChange={(to) => {
              setRange({...range, to})
            }}
          />
        </div>
        {valid ? null : <Callout tone="refused" text={ru.reports.rangeWrong} />}
      </div>
      {error === undefined ? null : <LoadError error={error} onRetry={retry} />}
      {team === undefined ? (
        error === undefined && valid ? (
          <Loading />
        ) : null
      ) : (
        <>
          <Kpi
            cells={[
              {label: t.closed, value: formatCount(team.closed_orders)},
              {label: t.revenue, value: money(team.revenue_cents)},
              {label: t.people, value: formatCount(team.rows.length)},
            ]}
          />
          <TableBox label={ru.nav.team}>
            <thead>
              <tr>
                <th className={TH}>{t.person}</th>
                <th className={TH}>{t.role}</th>
                <th className={TH_NUM}>{t.open}</th>
                <th className={TH_NUM}>{t.closedShort}</th>
                <th className={TH_NUM}>{t.cancelled}</th>
                <th className={TH_NUM}>{t.revenueShort}</th>
              </tr>
            </thead>
            <tbody>
              {team.rows.map((row) => (
                <tr key={row.user_id}>
                  <td className={TD}>{row.name}</td>
                  <td className={TD}>{ru.roles[row.role]}</td>
                  <td className={TD_NUM}>{formatCount(row.open_orders)}</td>
                  <td className={TD_NUM}>{formatCount(row.closed_orders)}</td>
                  <td className={TD_NUM}>{formatCount(row.cancelled_orders)}</td>
                  <td className={TD_NUM}>{money(row.revenue_cents)}</td>
                </tr>
              ))}
            </tbody>
          </TableBox>
        </>
      )}
    </>
  )
}

import {useState} from 'react'
import {usePassport} from '@/app/userContext'
import {BarChart} from '@/components/Chart/BarChart'
import {LineChart} from '@/components/Chart/LineChart'
import {Callout} from '@/components/Callout/Callout'
import {TextField} from '@/components/Field/TextField'
import {Kpi} from '@/components/Kpi/Kpi'
import {Empty, LoadError, Loading} from '@/components/LoadState/LoadState'
import {PageHead} from '@/components/PageHead/PageHead'
import {Section} from '@/components/Section/Section'
import {Segmented} from '@/components/Segmented/Segmented'
import {categoryRows, itemRows, ReportTable} from '@/features/reports/ReportsPage/components/ReportTables'
import {presetRange, validRange, type Preset} from '@/features/reports/ReportsPage/logic/presets'
import {useMoney} from '@/hooks/useMoney'
import {useReport} from '@/hooks/useReport'
import {formatCount, formatDayShort} from '@/lib/format'
import {ru} from '@/texts/ru'

type Choice = Preset | 'own'

const t = ru.reports

const CHOICES: readonly {value: Choice; label: string}[] = [
  {value: 'week', label: t.presets.week},
  {value: 'month', label: t.presets.month},
  {value: 'quarter', label: t.presets.quarter},
  {value: 'year', label: t.presets.year},
  {value: 'own', label: t.presets.own},
]

export const ReportsPage = () => {
  const passport = usePassport()
  const {money, short} = useMoney()
  const [choice, setChoice] = useState<Choice>('month')
  const [own, setOwn] = useState(presetRange('month', passport.to))
  const range = choice === 'own' ? own : presetRange(choice, passport.to)
  const valid = validRange(range.from, range.to)
  const {report, error, retry} = useReport(valid ? range : null)
  return (
    <>
      <PageHead title={ru.nav.reports} lead={valid ? t.range(range.from, range.to) : undefined} />
      <div className="flex flex-col gap-4">
        <Segmented label={ru.nav.reports} options={CHOICES} value={choice} onChange={setChoice} />
        {choice === 'own' ? (
          <div className="tablet:grid-cols-2 grid max-w-xl grid-cols-1 gap-3">
            <TextField
              label={t.from}
              type="date"
              value={own.from}
              onChange={(from) => {
                setOwn({...own, from})
              }}
            />
            <TextField
              label={t.to}
              type="date"
              value={own.to}
              onChange={(to) => {
                setOwn({...own, to})
              }}
            />
          </div>
        ) : null}
        {valid ? null : <Callout tone="refused" text={t.rangeWrong} />}
      </div>
      {error === undefined ? null : <LoadError error={error} onRetry={retry} />}
      {report === undefined ? (
        error === undefined && valid ? (
          <Loading />
        ) : null
      ) : report.days.length === 0 ? (
        <Empty text={t.empty} />
      ) : (
        <>
          <Kpi
            cells={[
              {label: t.revenue, value: money(report.revenue_cents)},
              {label: t.qty, value: formatCount(report.qty)},
              {label: t.days, value: formatCount(report.days.length)},
            ]}
          />
          <Section title={t.byDay}>
            <LineChart
              label={t.byDay}
              labels={report.days.map((day) => ({key: day.day, text: formatDayShort(day.day)}))}
              series={[
                {name: t.revenue, values: report.days.map((day) => day.revenue_cents), color: 'var(--color-orange)'},
              ]}
              formatY={short}
            />
          </Section>
          <Section title={t.byWeekday}>
            <BarChart
              label={t.byWeekday}
              bars={report.weekdays.map((entry) => ({
                key: String(entry.weekday),
                label: t.weekdays[entry.weekday - 1] ?? String(entry.weekday),
                value: entry.revenue_cents,
              }))}
              formatY={short}
            />
          </Section>
          <div className="wide:grid-cols-2 grid grid-cols-1 gap-8">
            <Section title={t.byCategory}>
              <ReportTable label={t.byCategory} head={t.category} rows={categoryRows(report)} money={money} />
            </Section>
            <Section title={t.byItem}>
              <ReportTable label={t.byItem} head={t.item} rows={itemRows(report)} money={money} />
            </Section>
          </div>
        </>
      )}
    </>
  )
}

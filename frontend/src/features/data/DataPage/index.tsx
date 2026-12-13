import {usePassport} from '@/app/userContext'
import {LineChart} from '@/components/Chart/LineChart'
import {Kpi} from '@/components/Kpi/Kpi'
import {PageHead} from '@/components/PageHead/PageHead'
import {Section} from '@/components/Section/Section'
import {formatCount, formatDayShort} from '@/lib/format'
import {ru} from '@/texts/ru'

export const DataPage = () => {
  const passport = usePassport()
  const t = ru.data
  const rows: readonly [string, string][] = [
    [t.license, passport.source.license],
    [t.currency, passport.source.currency],
    [t.period, t.range(passport.from, passport.to)],
  ]
  return (
    <>
      <PageHead title={t.title} lead={t.lead} />
      <dl className="border-hairline border-t">
        <div className="border-hairline tablet:flex-row flex flex-col gap-1 border-b py-3">
          <dt className="text-label text-contrast-60 tablet:w-48 flex-none">{t.source}</dt>
          <dd className="text-body">
            <a
              href={passport.source.url}
              target="_blank"
              rel="noreferrer"
              className="break-all underline underline-offset-4"
            >
              {passport.source.name}
            </a>
          </dd>
        </div>
        {rows.map(([label, value]) => (
          <div key={label} className="border-hairline tablet:flex-row flex flex-col gap-1 border-b py-3">
            <dt className="text-label text-contrast-60 tablet:w-48 flex-none">{label}</dt>
            <dd className="text-body break-words">{value}</dd>
          </div>
        ))}
      </dl>
      <Kpi
        cells={[
          {label: t.days, value: formatCount(passport.days)},
          {label: t.items, value: formatCount(passport.items)},
          {label: t.rows, value: formatCount(passport.rows)},
        ]}
      />
      <Section title={t.daily}>
        <LineChart
          label={t.daily}
          labels={passport.daily.map((point) => ({key: point.day, text: formatDayShort(point.day)}))}
          series={[{name: t.portions, values: passport.daily.map((point) => point.qty), color: 'var(--color-orange)'}]}
          formatY={formatCount}
        />
      </Section>
    </>
  )
}

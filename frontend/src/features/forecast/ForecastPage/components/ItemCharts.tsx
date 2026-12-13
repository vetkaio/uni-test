import {LineChart} from '@/components/Chart/LineChart'
import {LoadError, Loading} from '@/components/LoadState/LoadState'
import {Section} from '@/components/Section/Section'
import {factAndForecast} from '@/features/forecast/ForecastPage/logic/series'
import {useItemForecast} from '@/hooks/useForecast'
import {formatCount, formatDayShort} from '@/lib/format'
import {ru} from '@/texts/ru'

export const ItemCharts = ({itemId}: {itemId: number}) => {
  const {forecast, error, retry} = useItemForecast(itemId)
  if (error !== undefined) return <LoadError error={error} onRetry={retry} />
  if (forecast === undefined) return <Loading />
  const {days, fact, forecast: ahead} = factAndForecast(forecast)
  const t = ru.forecast
  return (
    <>
      <Section title={t.chartTitle(forecast.item.name)}>
        <LineChart
          label={t.chartTitle(forecast.item.name)}
          labels={days.map((day) => ({key: day, text: formatDayShort(day)}))}
          series={[
            {name: t.fact, values: fact, color: 'var(--color-contrast)'},
            {name: t.forecast, values: ahead, color: 'var(--color-orange)', dashed: true},
          ]}
          formatY={formatCount}
        />
      </Section>
      <Section title={t.backtestTitle} lead={t.backtestLead}>
        <LineChart
          label={t.backtestTitle}
          labels={forecast.backtest.map((point) => ({key: point.day, text: formatDayShort(point.day)}))}
          series={[
            {name: t.fact, values: forecast.backtest.map((point) => point.actual), color: 'var(--color-contrast)'},
            {name: t.network, values: forecast.backtest.map((point) => point.gru), color: 'var(--color-orange)'},
            {
              name: t.naiveWeek,
              values: forecast.backtest.map((point) => point.naive_week),
              color: 'var(--color-warning)',
              dashed: true,
            },
          ]}
          formatY={formatCount}
        />
      </Section>
    </>
  )
}

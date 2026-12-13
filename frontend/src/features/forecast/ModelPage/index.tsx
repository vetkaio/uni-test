import {Callout} from '@/components/Callout/Callout'
import {Kpi} from '@/components/Kpi/Kpi'
import {LoadError, Loading} from '@/components/LoadState/LoadState'
import {PageHead} from '@/components/PageHead/PageHead'
import {Section} from '@/components/Section/Section'
import {ScoresTable, SearchTable, VersionsTable} from '@/features/forecast/ModelPage/components/ModelTables'
import {useMetrics} from '@/hooks/useMetrics'
import {formatCount, formatDay, formatDecimal, percentText} from '@/lib/format'
import {ru} from '@/texts/ru'

const t = ru.model

export const ModelPage = () => {
  const {metrics, error, retry} = useMetrics()
  const body = () => {
    if (error?.code === 'model_missing') return <Callout tone="notice" label={ru.modelMissing} text={error.message} />
    if (error !== undefined) return <LoadError error={error} onRetry={retry} />
    if (metrics === undefined) return <Loading />
    const split: readonly [string, [string, string]][] = [
      [t.train, metrics.split.train],
      [t.validation, metrics.split.validation],
      [t.test, metrics.split.test],
    ]
    return (
      <>
        <Kpi
          cells={[
            {label: t.dailyAccuracy, value: percentText(metrics.accuracy_percent)},
            ...(metrics.weekly_accuracy_percent === undefined
              ? []
              : [{label: t.weeklyAccuracy, value: percentText(metrics.weekly_accuracy_percent)}]),
            {label: t.data, value: t.dataSize(metrics.data.items, metrics.data.rows)},
          ]}
        />
        <Section
          title={t.split}
          lead={`${t.dataRange(metrics.data.from, metrics.data.to)}. ${t.horizon(metrics.horizon_days)}`}
        >
          <ul className="tablet:grid-cols-3 grid grid-cols-1 gap-2">
            {split.map(([label, [from, to]]) => (
              <li key={label} className="bg-plate flex flex-col gap-1 p-4">
                <span className="text-label text-contrast-60">{label}</span>
                <span className="text-body">{`${formatDay(from)} — ${formatDay(to)}`}</span>
              </li>
            ))}
          </ul>
        </Section>
        <Section title={t.chosen}>
          <Kpi
            cells={[
              {label: t.window, value: formatCount(metrics.chosen.window)},
              {label: `${t.layers} · ${t.hidden}`, value: `${metrics.chosen.layers} · ${metrics.chosen.hidden}`},
              {
                label: `${t.learningRate} · ${t.epochs}`,
                value: `${formatDecimal(metrics.chosen.learning_rate)} · ${metrics.chosen.epochs}`,
              },
            ]}
          />
        </Section>
        <Section title={t.scores} lead={t.scoresLead}>
          <ScoresTable metrics={metrics} />
        </Section>
        <Section title={t.versions}>
          <VersionsTable metrics={metrics} />
        </Section>
        <Section title={t.runs}>
          <SearchTable metrics={metrics} />
        </Section>
        {metrics.plots.length === 0 ? null : (
          <Section title={t.plots}>
            <div className="desktop:grid-cols-2 grid grid-cols-1 gap-4">
              {metrics.plots.map((src, at) => (
                <img key={src} src={src} alt={t.plotAlt(at + 1)} loading="lazy" className="bg-contrast w-full" />
              ))}
            </div>
          </Section>
        )}
      </>
    )
  }
  return (
    <>
      <PageHead title={ru.nav.model} />
      {body()}
    </>
  )
}

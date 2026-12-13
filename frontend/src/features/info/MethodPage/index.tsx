import {Callout} from '@/components/Callout/Callout'
import {Kpi} from '@/components/Kpi/Kpi'
import {LoadError, Loading} from '@/components/LoadState/LoadState'
import {PageHead} from '@/components/PageHead/PageHead'
import {Section} from '@/components/Section/Section'
import {useMetrics} from '@/hooks/useMetrics'
import {formatDay, formatDecimal} from '@/lib/format'
import {ru} from '@/texts/ru'

const Live = () => {
  const {metrics, error, retry} = useMetrics()
  if (error?.code === 'model_missing') return <Callout tone="notice" label={ru.modelMissing} text={error.message} />
  if (error !== undefined) return <LoadError error={error} onRetry={retry} />
  if (metrics === undefined) return <Loading />
  const m = ru.model
  return (
    <>
      <Kpi
        cells={[
          {label: m.window, value: String(metrics.chosen.window)},
          {label: `${m.layers} · ${m.hidden}`, value: `${metrics.chosen.layers} · ${metrics.chosen.hidden}`},
          {
            label: `${m.learningRate} · ${m.epochs}`,
            value: `${formatDecimal(metrics.chosen.learning_rate)} · ${metrics.chosen.epochs}`,
          },
        ]}
      />
      <ul className="text-body flex flex-col gap-1">
        <li>{`${m.train}: ${formatDay(metrics.split.train[0])} — ${formatDay(metrics.split.train[1])}`}</li>
        <li>{`${m.validation}: ${formatDay(metrics.split.validation[0])} — ${formatDay(metrics.split.validation[1])}`}</li>
        <li>{`${m.test}: ${formatDay(metrics.split.test[0])} — ${formatDay(metrics.split.test[1])}`}</li>
        <li>{m.horizon(metrics.horizon_days)}</li>
      </ul>
    </>
  )
}

export const MethodPage = () => (
  <>
    <PageHead title={ru.nav.method} lead={ru.method.lead} />
    {ru.method.blocks.map((block) => (
      <Section key={block.title} title={block.title}>
        <ul className="flex max-w-3xl flex-col gap-2">
          {block.lines.map((line) => (
            <li key={line} className="text-body">
              {line}
            </li>
          ))}
        </ul>
      </Section>
    ))}
    <Section title={ru.method.live}>
      <Live />
    </Section>
  </>
)

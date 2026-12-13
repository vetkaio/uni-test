import {Callout} from '@/components/Callout/Callout'
import {Kpi} from '@/components/Kpi/Kpi'
import {LoadError, Loading} from '@/components/LoadState/LoadState'
import {useMetrics} from '@/hooks/useMetrics'
import {formatPercent, percentText} from '@/lib/format'
import {ru} from '@/texts/ru'

export const AccuracyBlock = () => {
  const {metrics, error, retry} = useMetrics()
  if (error?.code === 'model_missing') return <Callout tone="notice" label={ru.modelMissing} text={error.message} />
  if (error !== undefined) return <LoadError error={error} onRetry={retry} />
  if (metrics === undefined) return <Loading />
  const best = metrics.scores.reduce((top, score) => (score.wape < top.wape ? score : top))
  return (
    <Kpi
      cells={[
        {label: ru.model.dailyAccuracy, value: percentText(metrics.accuracy_percent)},
        ...(metrics.weekly_accuracy_percent === undefined
          ? []
          : [{label: ru.model.weeklyAccuracy, value: percentText(metrics.weekly_accuracy_percent)}]),
        {label: ru.landing.bestWape(best.title), value: formatPercent(best.wape)},
      ]}
    />
  )
}

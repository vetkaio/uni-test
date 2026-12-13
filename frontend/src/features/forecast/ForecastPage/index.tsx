import {BrainCircuit} from 'lucide-react'
import {useState} from 'react'
import {usePassport} from '@/app/userContext'
import {Button} from '@/components/Button/Button'
import {Callout} from '@/components/Callout/Callout'
import {LoadError, Loading} from '@/components/LoadState/LoadState'
import {PageHead} from '@/components/PageHead/PageHead'
import {ItemCharts} from '@/features/forecast/ForecastPage/components/ItemCharts'
import {OverviewTable} from '@/features/forecast/ForecastPage/components/OverviewTable'
import {useForecastOverview} from '@/hooks/useForecast'
import {ru} from '@/texts/ru'

export const ForecastPage = () => {
  const {overview, error, retry} = useForecastOverview()
  const passport = usePassport()
  const [picked, setPicked] = useState<number | null>(null)
  const head = (
    <PageHead
      title={ru.nav.forecast}
      lead={overview === undefined ? undefined : ru.forecast.overview(overview.from, overview.to)}
      actions={<Button label={ru.nav.model} icon={BrainCircuit} to="/forecast/model" />}
    />
  )
  if (error?.code === 'model_missing')
    return (
      <>
        {head}
        <Callout tone="notice" label={ru.modelMissing} text={error.message} />
      </>
    )
  const shown = picked ?? overview?.items[0]?.item_id ?? null
  return (
    <>
      {head}
      <p className="text-note text-contrast-60">
        {ru.data.source}:{' '}
        <a
          href={passport.source.url}
          target="_blank"
          rel="noreferrer"
          className="text-contrast underline underline-offset-4"
        >
          {passport.source.name}
        </a>
      </p>
      {error === undefined ? null : <LoadError error={error} onRetry={retry} />}
      {overview === undefined ? (
        error === undefined ? (
          <Loading />
        ) : null
      ) : (
        <>
          <OverviewTable items={overview.items} picked={shown} onPick={setPicked} />
          {shown === null ? null : <ItemCharts itemId={shown} />}
        </>
      )}
    </>
  )
}

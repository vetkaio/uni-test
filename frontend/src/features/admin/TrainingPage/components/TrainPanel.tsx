import {RefreshCw} from 'lucide-react'
import {Button} from '@/components/Button/Button'
import {Callout} from '@/components/Callout/Callout'
import {Empty, LoadError, Loading} from '@/components/LoadState/LoadState'
import {Section} from '@/components/Section/Section'
import {TableBox, TD, TH} from '@/components/TableBox/TableBox'
import {useAction} from '@/hooks/useAction'
import {useTrainRuns} from '@/hooks/useTrainRuns'
import {formatMoment} from '@/lib/format'
import {ru} from '@/texts/ru'

const t = ru.model

export const TrainPanel = () => {
  const {runs, running, error, retry, start} = useTrainRuns()
  const {busy, run} = useAction()
  return (
    <Section
      title={t.trainRuns}
      actions={
        <Button
          label={t.retrain}
          tone="orange"
          icon={RefreshCw}
          busy={busy}
          disabled={running}
          onClick={() => void run(start, t.retrainStarted)}
        />
      }
    >
      {running ? <Callout text={t.running} /> : null}
      {error === undefined ? null : <LoadError error={error} onRetry={retry} />}
      {runs === undefined ? (
        error === undefined ? (
          <Loading />
        ) : null
      ) : runs.length === 0 ? (
        <Empty text={t.runsEmpty} />
      ) : (
        <TableBox label={t.trainRuns}>
          <thead>
            <tr>
              <th className={TH}>{t.started}</th>
              <th className={TH}>{t.who}</th>
              <th className={TH}>{t.state}</th>
              <th className={TH}>{t.finished}</th>
              <th className={TH}>{t.message}</th>
            </tr>
          </thead>
          <tbody>
            {runs.map((row) => (
              <tr key={row.id}>
                <td className={TD}>{formatMoment(row.started_at)}</td>
                <td className={TD}>{row.started_by.name}</td>
                <td className={TD}>{t.runStates[row.status]}</td>
                <td className={TD}>{row.finished_at === null ? '—' : formatMoment(row.finished_at)}</td>
                <td className={TD}>{row.message ?? '—'}</td>
              </tr>
            ))}
          </tbody>
        </TableBox>
      )}
    </Section>
  )
}

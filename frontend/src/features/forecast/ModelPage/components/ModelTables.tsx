import {TableBox, TD, TD_NUM, TH, TH_NUM} from '@/components/TableBox/TableBox'
import type {Metrics} from '@/lib/api/types'
import {formatDecimal, formatPercent} from '@/lib/format'
import {ru} from '@/texts/ru'

const t = ru.model

export const ScoresTable = ({metrics}: {metrics: Metrics}) => {
  const best = metrics.scores.reduce((top, score) => (score.wape < top.wape ? score : top))
  return (
    <TableBox label={t.scores}>
      <thead>
        <tr>
          <th className={TH}>{t.modelName}</th>
          <th className={TH_NUM}>MAE</th>
          <th className={TH_NUM}>RMSE</th>
          <th className={TH_NUM}>WAPE</th>
        </tr>
      </thead>
      <tbody>
        {metrics.scores.map((score) => (
          <tr key={score.name} className={score.name === best.name ? 'bg-chip' : undefined}>
            <td className={TD}>
              {score.title}
              {score.name === best.name ? <span className="text-label text-orange ml-2">{t.best}</span> : null}
            </td>
            <td className={TD_NUM}>{formatDecimal(score.mae)}</td>
            <td className={TD_NUM}>{formatDecimal(score.rmse)}</td>
            <td className={TD_NUM}>{formatPercent(score.wape)}</td>
          </tr>
        ))}
      </tbody>
    </TableBox>
  )
}

export const VersionsTable = ({metrics}: {metrics: Metrics}) => {
  const weekly = metrics.models.some((model) => model.weekly_wape !== undefined)
  return (
    <TableBox label={t.versions}>
      <thead>
        <tr>
          <th className={TH}>{t.modelName}</th>
          <th className={TH}>{t.file}</th>
          <th className={TH}>{t.change}</th>
          <th className={TH_NUM}>MAE</th>
          <th className={TH_NUM}>RMSE</th>
          <th className={TH_NUM}>WAPE</th>
          {weekly ? <th className={TH_NUM}>{t.weeklyWape}</th> : null}
        </tr>
      </thead>
      <tbody>
        {metrics.models.map((model) => (
          <tr key={model.file}>
            <td className={TD}>{model.title}</td>
            <td className={`${TD} break-all`}>{model.file}</td>
            <td className={`${TD} min-w-64`}>{model.change}</td>
            <td className={TD_NUM}>{formatDecimal(model.mae)}</td>
            <td className={TD_NUM}>{formatDecimal(model.rmse)}</td>
            <td className={TD_NUM}>{formatPercent(model.wape)}</td>
            {weekly ? (
              <td className={TD_NUM}>{model.weekly_wape === undefined ? '—' : formatPercent(model.weekly_wape)}</td>
            ) : null}
          </tr>
        ))}
      </tbody>
    </TableBox>
  )
}

export const SearchTable = ({metrics}: {metrics: Metrics}) => (
  <TableBox label={t.runs}>
    <thead>
      <tr>
        <th className={TH_NUM}>{t.run}</th>
        <th className={TH_NUM}>{t.window}</th>
        <th className={TH_NUM}>{t.layers}</th>
        <th className={TH_NUM}>{t.hidden}</th>
        <th className={TH_NUM}>{t.learningRate}</th>
        <th className={TH_NUM}>{t.epochs}</th>
        <th className={TH_NUM}>{t.valMae}</th>
        <th className={TH_NUM}>{t.valWape}</th>
      </tr>
    </thead>
    <tbody>
      {metrics.runs.map((run) => (
        <tr key={run.run} className={run.chosen ? 'bg-chip' : undefined}>
          <td className={TD_NUM}>
            {run.run}
            {run.chosen ? <span className="text-label text-orange ml-2">{t.chosenRun}</span> : null}
          </td>
          <td className={TD_NUM}>{run.window}</td>
          <td className={TD_NUM}>{run.layers}</td>
          <td className={TD_NUM}>{run.hidden}</td>
          <td className={TD_NUM}>{formatDecimal(run.learning_rate)}</td>
          <td className={TD_NUM}>{run.epochs}</td>
          <td className={TD_NUM}>{formatDecimal(run.val_mae)}</td>
          <td className={TD_NUM}>{formatPercent(run.val_wape)}</td>
        </tr>
      ))}
    </tbody>
  </TableBox>
)

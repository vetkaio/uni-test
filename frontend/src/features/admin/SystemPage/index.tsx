import {Empty, LoadError, Loading} from '@/components/LoadState/LoadState'
import {PageHead} from '@/components/PageHead/PageHead'
import {Section} from '@/components/Section/Section'
import {TableBox, TD, TD_NUM, TH, TH_NUM} from '@/components/TableBox/TableBox'
import {useSystem} from '@/hooks/useSystem'
import {formatCount} from '@/lib/format'
import {ru} from '@/texts/ru'

const t = ru.system

const TITLES: Readonly<Record<string, string>> = t.tables

export const SystemPage = () => {
  const {system, error, retry} = useSystem()
  return (
    <>
      <PageHead title={ru.nav.system} lead={t.lead} />
      {error === undefined ? null : <LoadError error={error} onRetry={retry} />}
      {system === undefined ? (
        error === undefined ? (
          <Loading />
        ) : null
      ) : (
        <>
          <Section title={t.database} lead={t.databaseKind(system.database)}>
            <TableBox label={t.database}>
              <thead>
                <tr>
                  <th className={TH}>{t.table}</th>
                  <th className={TH_NUM}>{t.rows}</th>
                </tr>
              </thead>
              <tbody>
                {system.tables.map((table) => (
                  <tr key={table.name}>
                    <td className={TD}>{TITLES[table.name] ?? table.name}</td>
                    <td className={TD_NUM}>{formatCount(table.rows)}</td>
                  </tr>
                ))}
              </tbody>
            </TableBox>
          </Section>
          <Section title={t.models}>
            {system.models.length === 0 ? (
              <Empty text={t.modelsEmpty} />
            ) : (
              <TableBox label={t.models}>
                <thead>
                  <tr>
                    <th className={TH}>{t.file}</th>
                    <th className={TH_NUM}>{t.size}</th>
                  </tr>
                </thead>
                <tbody>
                  {system.models.map((model) => (
                    <tr key={model.file}>
                      <td className={TD}>{model.file}</td>
                      <td className={TD_NUM}>{ru.size(model.size_bytes)}</td>
                    </tr>
                  ))}
                </tbody>
              </TableBox>
            )}
          </Section>
        </>
      )}
    </>
  )
}

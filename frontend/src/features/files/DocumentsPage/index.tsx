import {Download} from 'lucide-react'
import {useState} from 'react'
import {usePassport} from '@/app/userContext'
import {Button} from '@/components/Button/Button'
import {Callout} from '@/components/Callout/Callout'
import {TextField} from '@/components/Field/TextField'
import {Empty, LoadError, Loading} from '@/components/LoadState/LoadState'
import {PageHead} from '@/components/PageHead/PageHead'
import {Section} from '@/components/Section/Section'
import {Segmented} from '@/components/Segmented/Segmented'
import {TableBox, TD, TD_NUM, TH, TH_NUM} from '@/components/TableBox/TableBox'
import {presetRange, validRange} from '@/features/reports/ReportsPage/logic/presets'
import {useAction} from '@/hooks/useAction'
import {useDocuments} from '@/hooks/useDocuments'
import type {DocumentFormat, DocumentKind} from '@/lib/api/types'
import {formatMoment} from '@/lib/format'
import {ru} from '@/texts/ru'

const t = ru.documents

const KINDS: readonly {value: DocumentKind; label: string}[] = [
  {value: 'sales_report', label: t.kinds.sales_report},
  {value: 'forecast_report', label: t.kinds.forecast_report},
]

const FORMATS: readonly {value: DocumentFormat; label: string}[] = [
  {value: 'xlsx', label: 'xlsx'},
  {value: 'docx', label: 'docx'},
]

export const DocumentsPage = () => {
  const passport = usePassport()
  const {documents, error, retry, build} = useDocuments()
  const {busy, run} = useAction()
  const [kind, setKind] = useState<DocumentKind>('sales_report')
  const [format, setFormat] = useState<DocumentFormat>('xlsx')
  const [range, setRange] = useState(presetRange('month', passport.to))
  const sales = kind === 'sales_report'
  const valid = !sales || validRange(range.from, range.to)
  return (
    <>
      <PageHead title={ru.nav.documents} lead={t.lead} />
      <form
        className="bg-plate flex flex-col gap-4 p-4"
        onSubmit={(event) => {
          event.preventDefault()
          if (!valid) return
          void run(() => build(sales ? {kind, format, ...range} : {kind, format}), t.built)
        }}
      >
        <Segmented label={t.kind} options={KINDS} value={kind} onChange={setKind} />
        <Segmented label={t.format} options={FORMATS} value={format} onChange={setFormat} />
        {sales ? (
          <div className="tablet:grid-cols-2 grid max-w-xl grid-cols-1 gap-3">
            <TextField
              label={ru.reports.from}
              type="date"
              value={range.from}
              onChange={(from) => {
                setRange({...range, from})
              }}
            />
            <TextField
              label={ru.reports.to}
              type="date"
              value={range.to}
              onChange={(to) => {
                setRange({...range, to})
              }}
            />
          </div>
        ) : null}
        {valid ? null : <Callout tone="refused" text={ru.reports.rangeWrong} />}
        <div>
          <Button label={t.build} tone="orange" type="submit" busy={busy} disabled={!valid} />
        </div>
      </form>
      <Section title={t.list}>
        {error === undefined ? null : <LoadError error={error} onRetry={retry} />}
        {documents === undefined ? (
          error === undefined ? (
            <Loading />
          ) : null
        ) : documents.length === 0 ? (
          <Empty text={t.empty} />
        ) : (
          <TableBox label={t.list}>
            <thead>
              <tr>
                <th className={TH}>{t.title}</th>
                <th className={TH}>{t.format}</th>
                <th className={TH_NUM}>{t.size}</th>
                <th className={TH}>{t.who}</th>
                <th className={TH}>{t.when}</th>
                <th className={TH} aria-label={t.download} />
              </tr>
            </thead>
            <tbody>
              {documents.map((document) => (
                <tr key={document.id}>
                  <td className={TD}>{document.title}</td>
                  <td className={TD}>{document.format}</td>
                  <td className={TD_NUM}>{ru.size(document.size_bytes)}</td>
                  <td className={TD}>{document.created_by.name}</td>
                  <td className={TD}>{formatMoment(document.created_at)}</td>
                  <td className={TD}>
                    <a
                      href={`/api/documents/${document.id}/file`}
                      download
                      className="text-action-row inline-flex items-center gap-2 underline underline-offset-4"
                    >
                      <Download aria-hidden size={16} className="text-contrast" />
                      {t.download}
                    </a>
                  </td>
                </tr>
              ))}
            </tbody>
          </TableBox>
        )}
      </Section>
    </>
  )
}

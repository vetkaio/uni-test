import {Download} from 'lucide-react'
import {useState} from 'react'
import {Button} from '@/components/Button/Button'
import {Field} from '@/components/Field/Field'
import {Empty, LoadError, Loading} from '@/components/LoadState/LoadState'
import {PageHead} from '@/components/PageHead/PageHead'
import {Section} from '@/components/Section/Section'
import {TableBox, TD, TD_NUM, TH, TH_NUM} from '@/components/TableBox/TableBox'
import {useAction} from '@/hooks/useAction'
import {useUploads} from '@/hooks/useUploads'
import {formatCount, formatMoment} from '@/lib/format'
import {ru} from '@/texts/ru'

const t = ru.uploads

export const UploadsPage = () => {
  const {uploads, error, retry, send} = useUploads()
  const {busy, run} = useAction()
  const [file, setFile] = useState<File | null>(null)
  return (
    <>
      <PageHead title={ru.nav.uploads} lead={t.lead} />
      <form
        className="bg-plate tablet:flex-row tablet:items-end flex flex-col gap-3 p-4"
        onSubmit={(event) => {
          event.preventDefault()
          const form = event.currentTarget
          if (file === null) return
          void run(() => send(file), t.sent).then((done) => {
            if (!done) return
            form.reset()
            setFile(null)
          })
        }}
      >
        <div className="flex-1">
          <Field label={t.file} hint={file === null ? t.pick : undefined}>
            {(control) => (
              <input
                {...control}
                type="file"
                accept=".csv,text/csv"
                onChange={(event) => {
                  setFile(event.target.files?.item(0) ?? null)
                }}
                className="text-body file:bg-chip file:text-contrast file:text-action-row min-h-field-h w-full file:mr-3 file:min-h-10 file:rounded-full file:border-0 file:px-4"
              />
            )}
          </Field>
        </div>
        <Button label={t.send} tone="orange" type="submit" busy={busy} disabled={file === null} />
      </form>
      <Section title={t.list}>
        {error === undefined ? null : <LoadError error={error} onRetry={retry} />}
        {uploads === undefined ? (
          error === undefined ? (
            <Loading />
          ) : null
        ) : uploads.length === 0 ? (
          <Empty text={t.empty} />
        ) : (
          <TableBox label={t.list}>
            <thead>
              <tr>
                <th className={TH}>{t.name}</th>
                <th className={TH_NUM}>{t.rows}</th>
                <th className={TH_NUM}>{t.size}</th>
                <th className={TH}>{t.who}</th>
                <th className={TH}>{t.when}</th>
                <th className={TH} aria-label={t.download} />
              </tr>
            </thead>
            <tbody>
              {uploads.map((upload) => (
                <tr key={upload.id}>
                  <td className={`${TD} break-all`}>{upload.filename}</td>
                  <td className={TD_NUM}>{formatCount(upload.rows)}</td>
                  <td className={TD_NUM}>{ru.size(upload.size_bytes)}</td>
                  <td className={TD}>{upload.uploaded_by.name}</td>
                  <td className={TD}>{formatMoment(upload.created_at)}</td>
                  <td className={TD}>
                    <a
                      href={`/api/uploads/${upload.id}/file`}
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

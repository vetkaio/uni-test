import {usePassport} from '@/app/userContext'
import {PageHead} from '@/components/PageHead/PageHead'
import {Section} from '@/components/Section/Section'
import {TableBox, TD, TH} from '@/components/TableBox/TableBox'
import {ru} from '@/texts/ru'

const t = ru.about

export const AboutPage = () => {
  const passport = usePassport()
  return (
    <>
      <PageHead title={t.title} lead={t.lead} />
      <Section title={t.processTitle}>
        <ol className="flex max-w-3xl list-decimal flex-col gap-2 pl-6">
          {t.process.map((step) => (
            <li key={step} className="text-body">
              {step}
            </li>
          ))}
        </ol>
      </Section>
      <Section title={t.rolesTitle} lead={t.rolesNote}>
        <ul className="flex flex-col gap-2">
          {t.roles.map((entry) => (
            <li key={entry.role} className="text-body">
              <span className="text-row-title">{ru.roles[entry.role]}</span> — {entry.text}
            </li>
          ))}
        </ul>
      </Section>
      <Section title={t.techTitle} lead={t.database}>
        <TableBox label={t.techTitle}>
          <tbody>
            {t.tech.map((entry) => (
              <tr key={entry.name}>
                <th className={TH}>{entry.name}</th>
                <td className={TD}>{entry.version}</td>
                <td className={TD}>{entry.part}</td>
              </tr>
            ))}
          </tbody>
        </TableBox>
      </Section>
      <Section title={t.dataTitle} lead={t.data}>
        <a
          href={passport.source.url}
          target="_blank"
          rel="noreferrer"
          className="text-body break-all underline underline-offset-4"
        >
          {passport.source.name}
        </a>
      </Section>
    </>
  )
}

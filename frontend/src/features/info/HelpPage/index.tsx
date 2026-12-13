import {PageHead} from '@/components/PageHead/PageHead'
import {Section} from '@/components/Section/Section'
import {ru} from '@/texts/ru'

export const HelpPage = () => (
  <>
    <PageHead title={ru.nav.help} lead={ru.help.lead} />
    {ru.help.roles.map((role) => (
      <Section key={role.title} title={role.title}>
        <ol className="flex max-w-3xl list-decimal flex-col gap-2 pl-6">
          {role.steps.map((step) => (
            <li key={step} className="text-body">
              {step}
            </li>
          ))}
        </ol>
      </Section>
    ))}
  </>
)

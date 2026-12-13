import {Link} from 'react-router'
import {menuFor} from '@/app/navigation'
import {viewerOf} from '@/app/roles'
import {usePassport, useViewerUser} from '@/app/userContext'
import {Kpi} from '@/components/Kpi/Kpi'
import {PageHead} from '@/components/PageHead/PageHead'
import {Section} from '@/components/Section/Section'
import {AccuracyBlock} from '@/features/home/HomePage/components/AccuracyBlock'
import {formatCount, formatDay} from '@/lib/format'
import {ru} from '@/texts/ru'

export const HomePage = () => {
  const passport = usePassport()
  const sections = menuFor(viewerOf(useViewerUser())).filter((item) => item.path !== '/')
  return (
    <>
      <PageHead title={ru.landing.title} lead={ru.landing.lead} />
      <Section title={ru.landing.dataTitle} lead={`${ru.landing.source}: ${passport.source.name}`}>
        <Kpi
          cells={[
            {label: ru.landing.period, value: `${formatDay(passport.from)} — ${formatDay(passport.to)}`},
            {label: ru.landing.days, value: formatCount(passport.days)},
            {label: ru.landing.dishes, value: formatCount(passport.items)},
          ]}
        />
        <p className="text-body text-contrast-60">
          {ru.landing.rows}: {formatCount(passport.rows)}.{' '}
          <a
            href={passport.source.url}
            target="_blank"
            rel="noreferrer"
            className="text-contrast underline underline-offset-4"
          >
            {passport.source.name}
          </a>
        </p>
      </Section>
      <Section title={ru.landing.accuracyTitle}>
        <AccuracyBlock />
      </Section>
      <Section title={ru.landing.sections}>
        <ul className="tablet:grid-cols-2 wide:grid-cols-3 grid grid-cols-1 gap-2">
          {sections.map(({path, title, icon: Icon}) => (
            <li key={path}>
              <Link to={path} className="bg-plate hover:bg-chip text-row-title flex min-h-16 items-center gap-3 px-4">
                <Icon aria-hidden size={22} className="text-orange flex-none" />
                {title}
              </Link>
            </li>
          ))}
        </ul>
      </Section>
    </>
  )
}

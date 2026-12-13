import {ChevronRight} from 'lucide-react'
import {Link} from 'react-router'
import type {Crumb} from '@/app/breadcrumbs'
import {FOCUS_RING} from '@/components/focusRing'
import {ru} from '@/texts/ru'

export const Breadcrumbs = ({crumbs}: {crumbs: readonly Crumb[]}) => (
  <nav aria-label={ru.shell.crumbs} className="min-w-0">
    <ol className="text-label flex flex-wrap items-center gap-1">
      {crumbs.map((crumb, at) => (
        <li key={crumb.to} className="flex min-w-0 items-center gap-1">
          {at === 0 ? null : <ChevronRight aria-hidden size={14} className="text-contrast flex-none" />}
          {at === crumbs.length - 1 ? (
            <span aria-current="page" className="text-contrast truncate">
              {crumb.label}
            </span>
          ) : (
            <Link
              to={crumb.to}
              className={`text-contrast-60 hover:text-contrast truncate underline-offset-4 hover:underline ${FOCUS_RING}`}
            >
              {crumb.label}
            </Link>
          )}
        </li>
      ))}
    </ol>
  </nav>
)

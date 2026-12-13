import {NAV, OUTSIDE_MENU} from '@/app/navigation'
import {ru} from '@/texts/ru'

export type Crumb = {label: string; to: string}

const DYNAMIC: readonly {pattern: RegExp; label: (id: string) => string}[] = [
  {pattern: /^\/orders\/(\d+)$/, label: ru.nav.order},
  {pattern: /^\/menu\/(\d+)$/, label: ru.nav.dish},
]

const titleOf = (path: string): string | undefined => {
  const item = NAV.find((entry) => entry.path === path)
  if (item !== undefined) return item.title
  const outside = OUTSIDE_MENU[path]
  if (outside !== undefined) return outside
  for (const route of DYNAMIC) {
    const id = route.pattern.exec(path)?.[1]
    if (id !== undefined) return route.label(id)
  }
  return undefined
}

export const crumbsFor = (pathname: string): Crumb[] => {
  const clean = pathname.length > 1 ? pathname.replace(/\/+$/, '') : pathname
  const home: Crumb = {label: ru.nav.home, to: '/'}
  if (clean === '/' || clean === '') return [home]
  const fullTitle = titleOf(clean)
  if (fullTitle === undefined) return [home, {label: ru.nav.notFound, to: clean}]
  const parts = clean.split('/').filter((part) => part !== '')
  const trail = parts.flatMap((_, at) => {
    const path = `/${parts.slice(0, at + 1).join('/')}`
    const label = titleOf(path)
    return label === undefined ? [] : [{label, to: path}]
  })
  return [home, ...trail]
}

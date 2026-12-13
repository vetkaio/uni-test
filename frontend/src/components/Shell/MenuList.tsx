import {Link, useLocation} from 'react-router'
import {activePath, GROUPS, menuFor} from '@/app/navigation'
import {FOCUS_RING} from '@/components/focusRing'
import type {Viewer} from '@/app/roles'
import {cn} from '@/lib/cn'
import {ru} from '@/texts/ru'

export const MenuList = ({viewer, onPick}: {viewer: Viewer; onPick?: () => void}) => {
  const {pathname} = useLocation()
  const items = menuFor(viewer)
  const active = activePath(pathname, items)
  return (
    <nav aria-label={ru.shell.mainMenu} className="flex flex-col gap-4 px-2 pb-6">
      {GROUPS.map((group) => ({...group, entries: items.filter((item) => item.group === group.id)}))
        .filter((group) => group.entries.length > 0)
        .map((group) => (
          <div key={group.id} className="flex flex-col">
            <span className="text-label text-contrast-60 px-4 py-2">{group.title}</span>
            {group.entries.map(({path, title, icon: Icon}) => (
              <Link
                key={path}
                to={path}
                onClick={onPick}
                aria-current={path === active ? 'page' : undefined}
                className={cn(
                  FOCUS_RING,
                  'text-row-title min-h-action-row flex items-center gap-3 rounded-full px-4',
                  path === active ? 'bg-contrast text-canvas' : 'text-contrast hover:bg-plate',
                )}
              >
                <Icon aria-hidden size={20} strokeWidth={2} className="flex-none" />
                <span className="truncate">{title}</span>
              </Link>
            ))}
          </div>
        ))}
    </nav>
  )
}

import {LogIn, LogOut, Menu} from 'lucide-react'
import type {Crumb} from '@/app/breadcrumbs'
import {Button} from '@/components/Button/Button'
import {FOCUS_RING} from '@/components/focusRing'
import {Breadcrumbs} from '@/components/Shell/Breadcrumbs'
import type {User} from '@/lib/api/types'
import {cn} from '@/lib/cn'
import {ru} from '@/texts/ru'

type TopBarProps = {
  user: User | null
  crumbs: readonly Crumb[]
  busy: boolean
  onMenu: () => void
  onSignOut: () => void
}

export const TopBar = ({user, crumbs, busy, onMenu, onSignOut}: TopBarProps) => (
  <header className="border-hairline bg-canvas z-layer-bar tablet:px-6 desktop:min-h-bar-h desktop:px-8 sticky top-0 flex flex-wrap items-center gap-x-4 gap-y-3 border-b px-4 py-3">
    <button
      type="button"
      onClick={onMenu}
      aria-label={ru.shell.openMenu}
      className={cn(
        FOCUS_RING,
        'min-h-action-row bg-chip text-action-row desktop:hidden flex items-center gap-2 rounded-full px-4',
      )}
    >
      <Menu aria-hidden size={20} className="text-contrast" />
      <span>{ru.product}</span>
    </button>
    <div className="desktop:order-none desktop:w-auto desktop:flex-1 order-last w-full">
      <Breadcrumbs crumbs={crumbs} />
    </div>
    {user === null ? (
      <div className="ml-auto">
        <Button label={ru.shell.signIn} icon={LogIn} size="small" tone="contrast" to="/login" />
      </div>
    ) : (
      <div className="ml-auto flex min-w-0 items-center gap-3">
        <div className="flex min-w-0 flex-col items-end">
          <span className="text-row-small max-w-48 truncate">{user.name}</span>
          <span className="text-micro text-contrast-60">{ru.roles[user.role]}</span>
        </div>
        <Button label={ru.shell.signOut} icon={LogOut} size="small" busy={busy} onClick={onSignOut} />
      </div>
    )}
  </header>
)

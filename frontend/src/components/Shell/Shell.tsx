import type {ReactNode} from 'react'
import {useLocation} from 'react-router'
import {crumbsFor} from '@/app/breadcrumbs'
import {viewerOf} from '@/app/roles'
import {useViewerUser} from '@/app/userContext'
import {Brand} from '@/components/Shell/Brand'
import {Drawer} from '@/components/Shell/Drawer'
import {MenuList} from '@/components/Shell/MenuList'
import {TopBar} from '@/components/Shell/TopBar'
import {useDocumentTitle} from '@/components/Shell/useDocumentTitle'
import {useDrawer} from '@/components/Shell/useDrawer'
import {useAction} from '@/hooks/useAction'
import {useMe} from '@/hooks/useMe'
import {ru} from '@/texts/ru'

export const Shell = ({children}: {children: ReactNode}) => {
  const user = useViewerUser()
  const viewer = viewerOf(user)
  const {signOut} = useMe()
  const {pathname} = useLocation()
  const drawer = useDrawer()
  const leaving = useAction()
  const crumbs = crumbsFor(pathname)
  useDocumentTitle(crumbs.at(-1)?.label ?? '')
  return (
    <div className="desktop:grid desktop:grid-cols-[var(--spacing-sidebar)_minmax(0,1fr)] min-h-svh">
      <aside className="border-hairline desktop:flex sticky top-0 hidden h-svh flex-col overflow-y-auto border-r">
        <Brand />
        <MenuList viewer={viewer} />
      </aside>
      <div className="flex min-h-svh min-w-0 flex-col">
        <TopBar
          user={user}
          crumbs={crumbs}
          busy={leaving.busy}
          onMenu={drawer.show}
          onSignOut={() => void leaving.run(signOut)}
        />
        <main className="tablet:px-6 desktop:px-8 desktop:py-8 mx-auto flex w-full max-w-[90rem] min-w-0 flex-1 flex-col gap-8 px-4 py-6">
          {children}
        </main>
        <footer className="border-hairline text-caption text-contrast-60 tablet:px-6 desktop:px-8 border-t px-4 py-4">
          {ru.shell.author}
        </footer>
      </div>
      {drawer.open ? <Drawer viewer={viewer} onClose={drawer.hide} /> : null}
    </div>
  )
}

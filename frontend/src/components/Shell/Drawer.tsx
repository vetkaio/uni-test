import {X} from 'lucide-react'
import {Button} from '@/components/Button/Button'
import {Brand} from '@/components/Shell/Brand'
import {MenuList} from '@/components/Shell/MenuList'
import type {Viewer} from '@/app/roles'
import {ru} from '@/texts/ru'

export const Drawer = ({viewer, onClose}: {viewer: Viewer; onClose: () => void}) => (
  <div className="z-layer-sheet desktop:hidden fixed inset-0">
    <button type="button" aria-label={ru.shell.closeMenu} onClick={onClose} className="bg-sheet-dim absolute inset-0" />
    <div
      role="dialog"
      aria-modal="true"
      aria-label={ru.shell.mainMenu}
      className="drawer-plate bg-canvas border-hairline w-drawer absolute inset-y-0 left-0 flex max-w-[85vw] flex-col overflow-y-auto border-r"
    >
      <div className="flex items-start justify-between pr-3">
        <Brand />
        <div className="pt-4">
          <Button label={ru.shell.closeMenu} icon={X} iconOnly onClick={onClose} />
        </div>
      </div>
      <MenuList viewer={viewer} onPick={onClose} />
    </div>
  </div>
)

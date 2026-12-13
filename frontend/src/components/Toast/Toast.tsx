import {Check, X} from 'lucide-react'
import {FOCUS_RING} from '@/components/focusRing'
import type {ToastTone} from '@/components/Toast/toastContext'
import {cn} from '@/lib/cn'

const SIGN = {done: Check, error: X}

const TONE = {done: 'bg-positive text-canvas', error: 'bg-danger text-contrast'}

export const Toast = ({text, tone, onDone}: {text: string; tone: ToastTone; onDone: () => void}) => {
  const Sign = SIGN[tone]
  return (
    <div
      role={tone === 'error' ? 'alert' : 'status'}
      className="toast-plate bg-chip text-contrast pointer-events-auto inline-flex max-w-full items-center rounded-full p-2"
    >
      <button type="button" onClick={onDone} className={cn('inline-flex min-w-0 items-center text-left', FOCUS_RING)}>
        <span className={cn('grid size-8 shrink-0 place-items-center rounded-full', TONE[tone])}>
          <Sign aria-hidden size={16} strokeWidth={2.25} />
        </span>
        <span className="text-tile-value line-clamp-3 px-3">{text}</span>
      </button>
    </div>
  )
}

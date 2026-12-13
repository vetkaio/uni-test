import {Check} from 'lucide-react'
import type {ReactNode} from 'react'
import {cn} from '@/lib/cn'

type CalloutProps = {
  tone?: 'info' | 'refused' | 'notice' | 'done'
  text: string
  label?: string
  children?: ReactNode
}

export const Callout = ({tone = 'info', text, label, children}: CalloutProps) => {
  if (tone === 'notice')
    return (
      <div role="note" className="bg-orange-10 flex flex-col gap-1 px-4 py-3">
        {label === undefined ? null : <span className="text-label text-orange">{label}</span>}
        <span className="text-body text-contrast">{text}</span>
        {children}
      </div>
    )
  if (tone === 'done')
    return (
      <div role="status" className="bg-positive text-canvas text-row-title flex items-center gap-3 p-4">
        <span
          aria-hidden
          className="bg-canvas text-positive flex size-7 flex-none items-center justify-center rounded-full"
        >
          <Check size={16} strokeWidth={3} />
        </span>
        <span>{text}</span>
      </div>
    )
  return (
    <div
      role={tone === 'refused' ? 'alert' : 'status'}
      className={cn(
        'text-callout text-contrast flex flex-col gap-3 px-4 py-3',
        tone === 'refused' ? 'bg-danger' : 'bg-plate',
      )}
    >
      {label === undefined ? null : <span className="text-label">{label}</span>}
      <span>{text}</span>
      {children}
    </div>
  )
}

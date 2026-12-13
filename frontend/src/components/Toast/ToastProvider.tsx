import type {ReactNode} from 'react'
import {Toast} from '@/components/Toast/Toast'
import {ToastContext} from '@/components/Toast/toastContext'
import {useToastList} from '@/components/Toast/useToastList'

export const ToastProvider = ({children}: {children: ReactNode}) => {
  const {list, show, dismiss} = useToastList()
  return (
    <ToastContext value={show}>
      {children}
      <div
        aria-live="polite"
        className="z-layer-toast pointer-events-none fixed inset-x-0 bottom-0 flex flex-col items-center gap-2 p-4"
      >
        {list.map((entry) => (
          <Toast
            key={entry.id}
            text={entry.text}
            tone={entry.tone}
            onDone={() => {
              dismiss(entry.id)
            }}
          />
        ))}
      </div>
    </ToastContext>
  )
}

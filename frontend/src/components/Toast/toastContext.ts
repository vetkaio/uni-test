import {createContext, use} from 'react'

export type ToastTone = 'done' | 'error'

export type ToastShow = (text: string, tone: ToastTone) => void

export const ToastContext = createContext<ToastShow | null>(null)

export const useToast = () => {
  const show = use(ToastContext)
  if (show === null) throw new Error('useToast вне ToastProvider')
  return show
}

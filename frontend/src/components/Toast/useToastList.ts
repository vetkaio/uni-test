import {useEffect, useRef, useState} from 'react'
import type {ToastTone} from '@/components/Toast/toastContext'

export type ToastEntry = {id: number; text: string; tone: ToastTone}

const LIFE_MS = {done: 3000, error: 7000}

export const useToastList = () => {
  const [list, setList] = useState<ToastEntry[]>([])
  const next = useRef(1)
  const head = list[0]
  useEffect(() => {
    if (head === undefined) return
    const timer = window.setTimeout(() => {
      setList((current) => current.filter((entry) => entry.id !== head.id))
    }, LIFE_MS[head.tone])
    return () => {
      window.clearTimeout(timer)
    }
  }, [head])
  const show = (text: string, tone: ToastTone) => {
    const id = next.current
    next.current += 1
    setList((current) => [...current, {id, text, tone}])
  }
  const dismiss = (id: number) => {
    setList((current) => current.filter((entry) => entry.id !== id))
  }
  return {list, show, dismiss}
}

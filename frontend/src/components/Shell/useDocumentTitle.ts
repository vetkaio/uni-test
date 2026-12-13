import {useEffect} from 'react'
import {ru} from '@/texts/ru'

export const useDocumentTitle = (title: string) => {
  useEffect(() => {
    document.title = `${title} — ${ru.product}`
  }, [title])
}

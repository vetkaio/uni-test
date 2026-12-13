import {useState} from 'react'
import {useToast} from '@/components/Toast/toastContext'
import {ru} from '@/texts/ru'

export const useAction = () => {
  const toast = useToast()
  const [busy, setBusy] = useState(false)
  const run = async (work: () => Promise<unknown>, done?: string) => {
    setBusy(true)
    try {
      await work()
      if (done !== undefined) toast(done, 'done')
      return true
    } catch (error) {
      toast(error instanceof Error ? error.message : ru.errors.network, 'error')
      return false
    } finally {
      setBusy(false)
    }
  }
  return {busy, run}
}

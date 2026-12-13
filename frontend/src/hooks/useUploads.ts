import useSWR from 'swr'
import {apiGet, apiPost, type ApiError} from '@/lib/api/client'
import type {Upload} from '@/lib/api/types'

export const useUploads = () => {
  const {data, error, mutate} = useSWR<{uploads: Upload[]}, ApiError>('/api/uploads', (path: string) =>
    apiGet<{uploads: Upload[]}>(path),
  )
  return {
    uploads: data?.uploads,
    error,
    retry: () => void mutate(),
    send: async (file: File) => {
      const form = new FormData()
      form.append('file', file)
      await apiPost<{upload: Upload}>('/api/uploads', form)
      await mutate()
    },
  }
}

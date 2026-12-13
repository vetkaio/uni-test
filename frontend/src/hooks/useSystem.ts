import useSWR from 'swr'
import {apiGet, type ApiError} from '@/lib/api/client'
import type {SystemStatus} from '@/lib/api/types'

export const useSystem = () => {
  const {data, error, mutate} = useSWR<SystemStatus, ApiError>('/api/system', (path: string) =>
    apiGet<SystemStatus>(path),
  )
  return {system: data, error, retry: () => void mutate()}
}

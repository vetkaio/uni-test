import useSWR from 'swr'
import {apiGet, type ApiError} from '@/lib/api/client'
import type {DataPassport} from '@/lib/api/types'

export const useData = () => {
  const {data, error, mutate} = useSWR<DataPassport, ApiError>('/api/data', (path: string) =>
    apiGet<DataPassport>(path),
  )
  return {passport: data, error, retry: () => void mutate()}
}

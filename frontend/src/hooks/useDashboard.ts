import useSWR from 'swr'
import {apiGet, type ApiError} from '@/lib/api/client'
import type {Dashboard} from '@/lib/api/types'

export const useDashboard = () => {
  const {data, error, mutate} = useSWR<Dashboard, ApiError>('/api/dashboard', (path: string) => apiGet<Dashboard>(path))
  return {dashboard: data, error, retry: () => void mutate()}
}

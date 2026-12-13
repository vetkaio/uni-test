import useSWR from 'swr'
import {apiGet, type ApiError} from '@/lib/api/client'
import type {Metrics} from '@/lib/api/types'

export const METRICS_PATH = '/api/metrics'

export const useMetrics = () => {
  const {data, error, mutate} = useSWR<Metrics, ApiError>(METRICS_PATH, (path: string) => apiGet<Metrics>(path))
  return {metrics: data, error, retry: () => void mutate()}
}

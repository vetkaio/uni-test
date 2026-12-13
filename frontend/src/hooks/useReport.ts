import useSWR from 'swr'
import {apiGet, query, type ApiError} from '@/lib/api/client'
import type {ReportSummary} from '@/lib/api/types'

export const useReport = (range: {from: string; to: string} | null) => {
  const key = range === null ? null : query('/api/reports/summary', range)
  const {data, error, mutate} = useSWR<ReportSummary, ApiError>(key, (path: string) => apiGet<ReportSummary>(path))
  return {report: data, error, retry: () => void mutate()}
}

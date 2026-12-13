import useSWR from 'swr'
import {apiGet, query, type ApiError} from '@/lib/api/client'
import type {TeamReport} from '@/lib/api/types'

export const useTeam = (range: {from: string; to: string} | null) => {
  const key = range === null ? null : query('/api/reports/team', range)
  const {data, error, mutate} = useSWR<TeamReport, ApiError>(key, (path: string) => apiGet<TeamReport>(path))
  return {team: data, error, retry: () => void mutate()}
}

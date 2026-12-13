import {useRef} from 'react'
import useSWR, {useSWRConfig} from 'swr'
import {apiGet, apiPost, type ApiError} from '@/lib/api/client'
import type {TrainingRunRow} from '@/lib/api/types'

const POLL_MS = 3000

const anyRunning = (runs: readonly TrainingRunRow[] | undefined) =>
  runs?.some((run) => run.status === 'running') === true

export const useTrainRuns = () => {
  const {mutate: mutateAll} = useSWRConfig()
  const wasRunning = useRef(false)
  const {data, error, mutate} = useSWR<{runs: TrainingRunRow[]}, ApiError>(
    '/api/train/runs',
    (path: string) => apiGet<{runs: TrainingRunRow[]}>(path),
    {
      refreshInterval: (latest) => (anyRunning(latest?.runs) ? POLL_MS : 0),
      onSuccess: (latest) => {
        const running = anyRunning(latest.runs)
        if (wasRunning.current && !running)
          void mutateAll(
            (key) =>
              typeof key === 'string' &&
              (key.startsWith('/api/forecast') || key === '/api/metrics' || key === '/api/dashboard'),
          )
        wasRunning.current = running
      },
    },
  )
  return {
    runs: data?.runs,
    running: anyRunning(data?.runs),
    error,
    retry: () => void mutate(),
    start: async () => {
      await apiPost<{started: true}>('/api/train')
      await mutate()
    },
  }
}

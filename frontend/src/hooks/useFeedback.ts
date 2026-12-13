import useSWR, {useSWRConfig} from 'swr'
import {apiGet, apiPost, type ApiError} from '@/lib/api/client'
import type {Feedback} from '@/lib/api/types'

const read = (path: string) => apiGet<{feedback: Feedback[]}>(path)

export type FeedbackInput = {topic: string; message: string; name?: string; email?: string}

const MINE = '/api/feedback/mine'

export const useSendFeedback = () => {
  const {mutate} = useSWRConfig()
  return async (input: FeedbackInput) => {
    await apiPost<{feedback: Feedback}>('/api/feedback', input)
    await mutate(MINE)
  }
}

export const useMyFeedback = () => {
  const {data, error, mutate} = useSWR<{feedback: Feedback[]}, ApiError>(MINE, read)
  return {feedback: data?.feedback, error, retry: () => void mutate()}
}

export const useAllFeedback = () => {
  const {data, error, mutate} = useSWR<{feedback: Feedback[]}, ApiError>('/api/feedback', read)
  return {
    feedback: data?.feedback,
    error,
    retry: () => void mutate(),
    answer: async (id: number, answer: string) => {
      await apiPost<{feedback: Feedback}>(`/api/feedback/${id}/answer`, {answer})
      await mutate()
    },
  }
}

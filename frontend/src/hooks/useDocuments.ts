import useSWR from 'swr'
import {apiGet, apiPost, type ApiError} from '@/lib/api/client'
import type {Document, DocumentFormat, DocumentKind} from '@/lib/api/types'

export type DocumentRequest = {kind: DocumentKind; format: DocumentFormat; from?: string; to?: string}

export const useDocuments = () => {
  const {data, error, mutate} = useSWR<{documents: Document[]}, ApiError>('/api/documents', (path: string) =>
    apiGet<{documents: Document[]}>(path),
  )
  return {
    documents: data?.documents,
    error,
    retry: () => void mutate(),
    build: async (request: DocumentRequest) => {
      await apiPost<{document: Document}>('/api/documents', request)
      await mutate()
    },
  }
}

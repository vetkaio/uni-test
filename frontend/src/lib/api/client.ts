import {mutate} from 'swr'
import type {ApiErrorBody} from '@/lib/api/types'
import {ru} from '@/texts/ru'

export const ME_PATH = '/api/me'

export type ApiError = Error & {name: 'ApiError'; code: string; status: number}

export const apiError = (status: number, code: string, message: string): ApiError =>
  Object.assign(new Error(message), {name: 'ApiError' as const, code, status})

export const isApiError = (value: unknown): value is ApiError => value instanceof Error && value.name === 'ApiError'

const isErrorBody = (value: unknown): value is ApiErrorBody => {
  if (typeof value !== 'object' || value === null || !('error' in value)) return false
  const error = value.error
  return (
    typeof error === 'object' &&
    error !== null &&
    'code' in error &&
    'message' in error &&
    typeof error.code === 'string' &&
    typeof error.message === 'string'
  )
}

const readJson = async (response: Response): Promise<unknown> => {
  const text = await response.text()
  if (text === '') return undefined
  try {
    return JSON.parse(text) as unknown
  } catch {
    throw apiError(response.status, 'bad_response', ru.errors.badResponse(response.status))
  }
}

const wire = (body: unknown): RequestInit => {
  if (body === undefined) return {headers: {Accept: 'application/json'}}
  if (body instanceof FormData) return {headers: {Accept: 'application/json'}, body}
  return {headers: {Accept: 'application/json', 'Content-Type': 'application/json'}, body: JSON.stringify(body)}
}

const send = async <T>(method: string, path: string, body?: unknown): Promise<T> => {
  let response: Response
  try {
    response = await fetch(path, {method, credentials: 'same-origin', ...wire(body)})
  } catch {
    throw apiError(0, 'network', ru.errors.network)
  }
  const payload = await readJson(response)
  if (response.ok) return payload as T
  if (response.status === 401 && path !== ME_PATH) void mutate(ME_PATH, null, {revalidate: false})
  if (isErrorBody(payload)) throw apiError(response.status, payload.error.code, payload.error.message)
  throw apiError(response.status, 'bad_response', ru.errors.badResponse(response.status))
}

export const apiGet = <T>(path: string) => send<T>('GET', path)

export const apiPost = <T>(path: string, body?: object) => send<T>('POST', path, body ?? {})

export const apiPatch = <T>(path: string, body: unknown) => send<T>('PATCH', path, body)

export const apiDelete = <T>(path: string) => send<T>('DELETE', path)

export const query = (path: string, params: Record<string, string | number | undefined>) => {
  const search = new URLSearchParams()
  for (const [key, value] of Object.entries(params)) if (value !== undefined) search.set(key, String(value))
  const text = search.toString()
  return text === '' ? path : `${path}?${text}`
}

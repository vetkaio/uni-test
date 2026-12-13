import useSWR from 'swr'
import {apiGet, apiPatch, apiPost, type ApiError} from '@/lib/api/client'
import type {Role, User} from '@/lib/api/types'

export type UserPatch = {name?: string; role?: Role; is_active?: boolean}

export const useUsers = () => {
  const {data, error, mutate} = useSWR<{users: User[]}, ApiError>('/api/users', (path: string) =>
    apiGet<{users: User[]}>(path),
  )
  return {
    users: data?.users,
    error,
    retry: () => void mutate(),
    addUser: async (input: {email: string; password: string; name: string; role: Role}) => {
      await apiPost<{user: User}>('/api/users', input)
      await mutate()
    },
    updateUser: async (id: number, patch: UserPatch) => {
      await apiPatch<{user: User}>(`/api/users/${id}`, patch)
      await mutate()
    },
  }
}

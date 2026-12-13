import useSWR, {useSWRConfig} from 'swr'
import {apiGet, apiPatch, apiPost, isApiError, ME_PATH, type ApiError} from '@/lib/api/client'
import type {User} from '@/lib/api/types'

const fetchMe = async (path: string): Promise<User | null> => {
  try {
    return (await apiGet<{user: User}>(path)).user
  } catch (error) {
    if (isApiError(error) && error.status === 401) return null
    throw error
  }
}

export const useMe = () => {
  const {data, error, mutate} = useSWR<User | null, ApiError>(ME_PATH, fetchMe)
  const {mutate: mutateAll} = useSWRConfig()
  const forgetOthers = () => mutateAll((key) => key !== ME_PATH, undefined, {revalidate: false})
  const enter = async (path: string, body: object) => {
    const {user} = await apiPost<{user: User}>(path, body)
    await forgetOthers()
    await mutate(user, {revalidate: false})
  }
  return {
    me: data,
    error,
    retry: () => void mutate(),
    signIn: (email: string, password: string) => enter('/api/auth/login', {email, password}),
    register: (email: string, password: string, name: string) => enter('/api/auth/register', {email, password, name}),
    signOut: async () => {
      await apiPost<Record<string, never>>('/api/auth/logout')
      await forgetOthers()
      await mutate(null, {revalidate: false})
    },
    rename: async (name: string) => {
      const {user} = await apiPatch<{user: User}>(ME_PATH, {name})
      await mutate(user, {revalidate: false})
    },
    changePassword: (current: string, next: string) =>
      apiPost<Record<string, never>>('/api/me/password', {current, next}),
  }
}

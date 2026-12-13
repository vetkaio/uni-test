import useSWR, {useSWRConfig} from 'swr'
import {apiGet, apiPatch, apiPost, type ApiError} from '@/lib/api/client'
import type {Category, MenuItem} from '@/lib/api/types'

export const MENU_PATH = '/api/menu'

export const menuItemPath = (id: number) => `/api/menu/items/${id}`

export type ItemPatch = {name?: string; price_cents?: number; category_id?: number; is_active?: boolean}

export const useMenuWrites = () => {
  const {mutate} = useSWRConfig()
  return {
    addCategory: async (name: string) => {
      await apiPost<{category: Category}>('/api/menu/categories', {name})
      await mutate(MENU_PATH)
    },
    addItem: async (input: {category_id: number; name: string; price_cents: number}) => {
      await apiPost<{item: MenuItem}>('/api/menu/items', input)
      await mutate(MENU_PATH)
    },
    updateItem: async (id: number, patch: ItemPatch) => {
      const {item} = await apiPatch<{item: MenuItem}>(menuItemPath(id), patch)
      await mutate(menuItemPath(id), {item}, {revalidate: false})
      await mutate(MENU_PATH)
    },
  }
}

export const useMenu = () => {
  const {data, error, mutate} = useSWR<{categories: Category[]}, ApiError>(MENU_PATH, (path: string) =>
    apiGet<{categories: Category[]}>(path),
  )
  return {categories: data?.categories, error, retry: () => void mutate(), ...useMenuWrites()}
}

export const useMenuItem = (id: number) => {
  const {data, error, mutate} = useSWR<{item: MenuItem}, ApiError>(menuItemPath(id), (path: string) =>
    apiGet<{item: MenuItem}>(path),
  )
  return {item: data?.item, error, retry: () => void mutate()}
}

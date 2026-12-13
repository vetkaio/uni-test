import useSWR, {useSWRConfig} from 'swr'
import {apiGet, apiPost, query, type ApiError} from '@/lib/api/client'
import type {Order, OrderChannel, OrderStatus} from '@/lib/api/types'

export type NewOrder = {table_no: number | null; channel: OrderChannel; lines: {item_id: number; qty: number}[]}

export const useRefreshOrders = () => {
  const {mutate} = useSWRConfig()
  return () => mutate((key) => typeof key === 'string' && (key.startsWith('/api/orders') || key === '/api/dashboard'))
}

export const useOrders = (day: string, status: OrderStatus) => {
  const {data, error, mutate} = useSWR<{orders: Order[]}, ApiError>(
    query('/api/orders', {status, day}),
    (path: string) => apiGet<{orders: Order[]}>(path),
  )
  return {orders: data?.orders, error, retry: () => void mutate()}
}

export const useMyOrders = () => {
  const {data, error, mutate} = useSWR<{orders: Order[]; limit: number}, ApiError>('/api/orders/mine', (path: string) =>
    apiGet<{orders: Order[]; limit: number}>(path),
  )
  return {orders: data?.orders, limit: data?.limit, error, retry: () => void mutate()}
}

export const useCreateOrder = () => {
  const refresh = useRefreshOrders()
  return async (draft: NewOrder) => {
    const {order} = await apiPost<{order: Order}>('/api/orders', draft)
    await refresh()
    return order
  }
}

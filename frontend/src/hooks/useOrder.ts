import useSWR from 'swr'
import {useRefreshOrders} from '@/hooks/useOrders'
import {apiDelete, apiGet, apiPost, type ApiError} from '@/lib/api/client'
import type {Order, PaymentMethod} from '@/lib/api/types'

export const useOrder = (id: number) => {
  const path = `/api/orders/${id}`
  const {data, error, mutate} = useSWR<{order: Order}, ApiError>(path, (key: string) => apiGet<{order: Order}>(key))
  const refresh = useRefreshOrders()
  const write = async (send: Promise<{order: Order}>) => {
    const answer = await send
    await mutate(answer, {revalidate: false})
    await refresh()
  }
  return {
    order: data?.order,
    error,
    retry: () => void mutate(),
    addLine: (item_id: number, qty: number) => write(apiPost(`${path}/lines`, {item_id, qty})),
    removeLine: (lineId: number) => write(apiDelete(`${path}/lines/${lineId}`)),
    close: (payment_method: PaymentMethod) => write(apiPost(`${path}/close`, {payment_method})),
    cancel: () => write(apiPost(`${path}/cancel`)),
  }
}

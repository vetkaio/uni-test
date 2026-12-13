import useSWR from 'swr'
import {apiGet, query, type ApiError} from '@/lib/api/client'
import type {ForecastOverview, ItemForecast} from '@/lib/api/types'

export const useForecastOverview = () => {
  const {data, error, mutate} = useSWR<ForecastOverview, ApiError>('/api/forecast/overview', (path: string) =>
    apiGet<ForecastOverview>(path),
  )
  return {overview: data, error, retry: () => void mutate()}
}

export const useItemForecast = (itemId: number | null) => {
  const key = itemId === null ? null : query('/api/forecast', {item_id: itemId})
  const {data, error, mutate} = useSWR<ItemForecast, ApiError>(key, (path: string) => apiGet<ItemForecast>(path))
  return {forecast: data, error, retry: () => void mutate()}
}

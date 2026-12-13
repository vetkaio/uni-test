import type {ItemForecast} from '@/lib/api/types'

export const factAndForecast = (data: ItemForecast) => {
  const days = [...data.history.map((point) => point.day), ...data.forecast.map((point) => point.day)]
  const fact = [...data.history.map((point) => point.qty), ...data.forecast.map(() => null)]
  const last = data.history.at(-1)
  const forecast = [
    ...data.history.map((_, at) => (at === data.history.length - 1 && last !== undefined ? last.qty : null)),
    ...data.forecast.map((point) => point.qty),
  ]
  return {days, fact, forecast}
}

export const changeShare = (lastWeek: number, next: number) => (lastWeek === 0 ? null : (next - lastWeek) / lastWeek)

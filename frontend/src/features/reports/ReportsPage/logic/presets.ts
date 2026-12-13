import {addDays} from '@/lib/dates'

export type Preset = 'week' | 'month' | 'quarter' | 'year'

const LENGTH: Record<Preset, number> = {week: 7, month: 30, quarter: 90, year: 365}

export const presetRange = (preset: Preset, lastDay: string) => ({
  from: addDays(lastDay, 1 - LENGTH[preset]),
  to: lastDay,
})

export const validRange = (from: string, to: string) => from !== '' && to !== '' && from <= to

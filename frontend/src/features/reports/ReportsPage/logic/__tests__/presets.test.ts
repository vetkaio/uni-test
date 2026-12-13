import {describe, expect, it} from 'vitest'
import {presetRange, validRange} from '@/features/reports/ReportsPage/logic/presets'

describe('presetRange', () => {
  it('ends every preset at the last day of data and counts that day in', () => {
    expect(presetRange('week', '2024-03-31')).toEqual({from: '2024-03-25', to: '2024-03-31'})
    expect(presetRange('month', '2024-03-31')).toEqual({from: '2024-03-02', to: '2024-03-31'})
    expect(presetRange('quarter', '2024-03-31')).toEqual({from: '2024-01-02', to: '2024-03-31'})
    expect(presetRange('year', '2024-12-31')).toEqual({from: '2024-01-02', to: '2024-12-31'})
  })
})

describe('validRange', () => {
  it('refuses a period that ends before it starts', () => {
    expect(validRange('2024-01-02', '2024-01-01')).toBe(false)
    expect(validRange('2024-01-01', '2024-01-01')).toBe(true)
    expect(validRange('', '2024-01-01')).toBe(false)
  })
})

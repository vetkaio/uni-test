import {describe, expect, it} from 'vitest'
import {addDays, todayLocal} from '@/lib/dates'
import {formatDay, formatDayShort, formatMoney, minorDigits, minorToInput, parseMoney} from '@/lib/format'

const plain = (text: string) => text.replace(/\s/g, ' ')

describe('formatMoney', () => {
  it('turns minor units into the currency of the data set', () => {
    expect(plain(formatMoney(125000, 'RUB'))).toBe('1 250,00 ₽')
    expect(plain(formatMoney(5, 'RUB'))).toBe('0,05 ₽')
    expect(plain(formatMoney(12345678, 'EUR'))).toBe('123 456,78 €')
    expect(plain(formatMoney(1250, 'JPY'))).toBe('1 250 ¥')
  })
  it('knows how many minor digits a currency has', () => {
    expect(minorDigits('RUB')).toBe(2)
    expect(minorDigits('JPY')).toBe(0)
  })
})

describe('parseMoney', () => {
  it('reads an amount with an optional fraction as whole minor units', () => {
    expect(parseMoney('1250', 2)).toBe(125000)
    expect(parseMoney('1 250,5', 2)).toBe(125050)
    expect(parseMoney('0.07', 2)).toBe(7)
    expect(parseMoney('300', 0)).toBe(300)
  })
  it('refuses what is not an amount', () => {
    expect(parseMoney('', 2)).toBeNull()
    expect(parseMoney('12,345', 2)).toBeNull()
    expect(parseMoney('-5', 2)).toBeNull()
    expect(parseMoney('3,5', 0)).toBeNull()
  })
  it('round-trips the edit form', () => {
    expect(minorToInput(125050, 2)).toBe('1250,50')
    expect(parseMoney(minorToInput(125050, 2), 2)).toBe(125050)
    expect(minorToInput(30000, 2)).toBe('300')
  })
})

describe('dates', () => {
  it('formats a day without shifting it by the time zone', () => {
    expect(formatDay('2026-12-13')).toBe('13 декабря 2026 г.')
    expect(formatDayShort('2026-01-02')).toBe('02.01')
  })
  it('adds days across months and years', () => {
    expect(addDays('2026-12-31', 1)).toBe('2027-01-01')
    expect(addDays('2026-03-01', -1)).toBe('2026-02-28')
  })
  it('takes the local calendar day', () => {
    expect(todayLocal(new Date(2026, 11, 13, 23, 30))).toBe('2026-12-13')
  })
})

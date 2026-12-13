import {describe, expect, it} from 'vitest'
import {addOne, draftTotal, parseTable, removeOne} from '@/features/orders/NewOrderPage/logic/draft'

const soup = {item_id: 1, name: 'Суп', price_cents: 25050}
const tea = {item_id: 2, name: 'Чай', price_cents: 9000}

describe('order draft', () => {
  it('sums every line as price times quantity', () => {
    const lines = addOne(addOne(addOne([], soup), soup), tea)
    expect(lines).toEqual([
      {...soup, qty: 2},
      {...tea, qty: 1},
    ])
    expect(draftTotal(lines)).toBe(25050 * 2 + 9000)
  })
  it('drops a line when its last portion is removed', () => {
    const lines = removeOne(addOne(addOne([], soup), tea), 2)
    expect(lines).toEqual([{...soup, qty: 1}])
    expect(draftTotal(removeOne(lines, 1))).toBe(0)
  })
  it('accepts only a whole positive table number', () => {
    expect(parseTable('12')).toBe(12)
    expect(parseTable(' 3 ')).toBe(3)
    expect(parseTable('0')).toBeNull()
    expect(parseTable('2.5')).toBeNull()
    expect(parseTable('')).toBeNull()
  })
})

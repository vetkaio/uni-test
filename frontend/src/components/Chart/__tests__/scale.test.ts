import {describe, expect, it} from 'vitest'
import {labelStep, linePath, linearScale, niceMax, seriesMax, ticks} from '@/components/Chart/logic/scale'

describe('linearScale', () => {
  it('maps the domain onto the range, inverted for the y axis', () => {
    const y = linearScale([0, 100], [200, 0])
    expect(y(0)).toBe(200)
    expect(y(100)).toBe(0)
    expect(y(25)).toBe(150)
  })
  it('puts every value at the start when the domain is a point', () => {
    expect(linearScale([5, 5], [10, 90])(5)).toBe(10)
  })
})

describe('niceMax and ticks', () => {
  it('rounds the top of the axis up to a readable number', () => {
    expect(niceMax(87)).toBe(100)
    expect(niceMax(130)).toBe(200)
    expect(niceMax(2400)).toBe(2500)
    expect(niceMax(0)).toBe(1)
  })
  it('splits the axis into equal steps from zero', () => {
    expect(ticks(100, 4)).toEqual([0, 25, 50, 75, 100])
  })
})

describe('linePath', () => {
  const x = (at: number) => at * 10
  const y = (value: number) => 100 - value
  it('draws one line through every point', () => {
    expect(linePath([1, 2, 3], x, y)).toBe('M0 99 L10 98 L20 97')
  })
  it('lifts the pen over missing values', () => {
    expect(linePath([null, 5, null, 7, 8], x, y)).toBe('M10 95 M30 93 L40 92')
  })
  it('draws nothing without values', () => {
    expect(linePath([null, null], x, y)).toBe('')
  })
})

describe('labelStep and seriesMax', () => {
  it('thins the x labels to fit the room', () => {
    expect(labelStep(63, 8)).toBe(8)
    expect(labelStep(7, 8)).toBe(1)
  })
  it('finds the highest value across series, skipping gaps', () => {
    expect(
      seriesMax([
        [1, null, 4],
        [null, 9],
      ]),
    ).toBe(9)
    expect(seriesMax([])).toBe(0)
  })
})

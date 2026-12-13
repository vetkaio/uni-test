export type Range = readonly [number, number]

export const linearScale = (domain: Range, range: Range) => {
  const [d0, d1] = domain
  const [r0, r1] = range
  return (value: number) => (d0 === d1 ? r0 : r0 + ((value - d0) * (r1 - r0)) / (d1 - d0))
}

export const niceMax = (max: number) => {
  if (!(max > 0)) return 1
  const step = 10 ** Math.floor(Math.log10(max))
  const ratio = max / step
  const nice = ratio <= 1 ? 1 : ratio <= 2 ? 2 : ratio <= 2.5 ? 2.5 : ratio <= 5 ? 5 : 10
  return nice * step
}

export const ticks = (max: number, count: number) => Array.from({length: count + 1}, (_, at) => (max * at) / count)

const round = (value: number) => Math.round(value * 10) / 10

export const linePath = (
  values: readonly (number | null)[],
  x: (at: number) => number,
  y: (value: number) => number,
) => {
  let path = ''
  let pen = false
  values.forEach((value, at) => {
    if (value === null) {
      pen = false
      return
    }
    path += `${path === '' ? '' : ' '}${pen ? 'L' : 'M'}${round(x(at))} ${round(y(value))}`
    pen = true
  })
  return path
}

export const labelStep = (count: number, room: number) => Math.max(1, Math.ceil(count / Math.max(1, room)))

export const seriesMax = (series: readonly (readonly (number | null)[])[]) =>
  series.reduce<number>(
    (top, values) => values.reduce<number>((high, value) => (value === null ? high : Math.max(high, value)), top),
    0,
  )

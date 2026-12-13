import {Legend} from '@/components/Chart/Legend'
import {labelStep, linePath, linearScale, niceMax, seriesMax, ticks} from '@/components/Chart/logic/scale'
import {useBoxWidth} from '@/components/Chart/useBoxWidth'

export type LineSeries = {name: string; values: readonly (number | null)[]; color: string; dashed?: boolean}

type LineChartProps = {
  label: string
  labels: readonly {key: string; text: string}[]
  series: readonly LineSeries[]
  formatY: (value: number) => string
  height?: number
}

const PAD = {top: 12, right: 12, bottom: 28, left: 64}

export const LineChart = ({label, labels, series, formatY, height = 260}: LineChartProps) => {
  const {ref, width} = useBoxWidth()
  const top = niceMax(seriesMax(series.map((line) => line.values)))
  const plotRight = Math.max(PAD.left + 1, width - PAD.right)
  const x = linearScale([0, Math.max(1, labels.length - 1)], [PAD.left, plotRight])
  const y = linearScale([0, top], [height - PAD.bottom, PAD.top])
  const step = labelStep(labels.length, Math.floor((plotRight - PAD.left) / 64))
  return (
    <figure className="flex min-w-0 flex-col gap-3">
      <div ref={ref} className="w-full">
        {width === 0 ? (
          <div style={{height}} />
        ) : (
          <svg role="img" aria-label={label} width={width} height={height} className="block">
            {ticks(top, 4).map((tick) => (
              <g key={tick}>
                <line x1={PAD.left} x2={plotRight} y1={y(tick)} y2={y(tick)} stroke="var(--color-hairline)" />
                <text x={PAD.left - 8} y={y(tick)} dy="0.32em" textAnchor="end" className="fill-contrast-60 text-micro">
                  {formatY(tick)}
                </text>
              </g>
            ))}
            {labels.map((tick, at) =>
              at % step === 0 ? (
                <text
                  key={tick.key}
                  x={x(at)}
                  y={height - 8}
                  textAnchor="middle"
                  className="fill-contrast-60 text-micro"
                >
                  {tick.text}
                </text>
              ) : null,
            )}
            {series.map((line) => (
              <path
                key={line.name}
                d={linePath(line.values, x, y)}
                fill="none"
                stroke={line.color}
                strokeWidth={2}
                strokeLinejoin="round"
                strokeLinecap="round"
                strokeDasharray={line.dashed === true ? '6 5' : undefined}
              />
            ))}
          </svg>
        )}
      </div>
      <Legend entries={series} />
    </figure>
  )
}

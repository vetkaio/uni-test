import {linearScale, niceMax, ticks} from '@/components/Chart/logic/scale'
import {useBoxWidth} from '@/components/Chart/useBoxWidth'

type Bar = {key: string; label: string; value: number}

type BarChartProps = {label: string; bars: readonly Bar[]; formatY: (value: number) => string; height?: number}

const PAD = {top: 12, right: 12, bottom: 28, left: 64}

export const BarChart = ({label, bars, formatY, height = 240}: BarChartProps) => {
  const {ref, width} = useBoxWidth()
  const top = niceMax(bars.reduce((high, bar) => Math.max(high, bar.value), 0))
  const plotRight = Math.max(PAD.left + 1, width - PAD.right)
  const slot = (plotRight - PAD.left) / Math.max(1, bars.length)
  const y = linearScale([0, top], [height - PAD.bottom, PAD.top])
  return (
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
          {bars.map((bar, at) => (
            <g key={bar.key}>
              <rect
                x={PAD.left + at * slot + slot * 0.18}
                y={y(bar.value)}
                width={slot * 0.64}
                height={Math.max(0, height - PAD.bottom - y(bar.value))}
                fill="var(--color-orange)"
              >
                <title>{`${bar.label}: ${formatY(bar.value)}`}</title>
              </rect>
              <text
                x={PAD.left + at * slot + slot / 2}
                y={height - 8}
                textAnchor="middle"
                className="fill-contrast-60 text-micro"
              >
                {bar.label}
              </text>
            </g>
          ))}
        </svg>
      )}
    </div>
  )
}

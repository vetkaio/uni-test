import {FOCUS_RING} from '@/components/focusRing'
import {cn} from '@/lib/cn'

type SegmentedProps<T extends string> = {
  label: string
  options: readonly {value: T; label: string}[]
  value: T
  onChange: (value: T) => void
}

export const Segmented = <T extends string>({label, options, value, onChange}: SegmentedProps<T>) => (
  <div
    role="radiogroup"
    aria-label={label}
    className="border-hairline tablet:w-fit grid w-full border-t border-l"
    style={{gridTemplateColumns: `repeat(${options.length}, minmax(0, 1fr))`}}
  >
    {options.map((option) => (
      <button
        key={option.value}
        type="button"
        role="radio"
        aria-checked={option.value === value}
        onClick={() => {
          onChange(option.value)
        }}
        className={cn(
          FOCUS_RING,
          'border-hairline min-h-segment-h text-segment min-w-0 truncate border-r border-b px-4',
          option.value === value ? 'bg-contrast text-canvas' : 'text-contrast',
        )}
      >
        {option.label}
      </button>
    ))}
  </div>
)

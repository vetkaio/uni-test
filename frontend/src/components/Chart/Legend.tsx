export type LegendEntry = {name: string; color: string; dashed?: boolean}

export const Legend = ({entries}: {entries: readonly LegendEntry[]}) => (
  <ul className="flex flex-wrap gap-x-4 gap-y-2">
    {entries.map((entry) => (
      <li key={entry.name} className="text-caption text-contrast flex items-center gap-2">
        <svg aria-hidden width="24" height="8">
          <line
            x1="0"
            y1="4"
            x2="24"
            y2="4"
            stroke={entry.color}
            strokeWidth="2.5"
            strokeDasharray={entry.dashed === true ? '5 4' : undefined}
          />
        </svg>
        {entry.name}
      </li>
    ))}
  </ul>
)

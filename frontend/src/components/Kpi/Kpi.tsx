export type KpiCell = {label: string; value: string}

export const Kpi = ({cells}: {cells: readonly KpiCell[]}) => (
  <div className="border-hairline tablet:grid-cols-3 grid grid-cols-1 border-t">
    {cells.map((cell) => (
      <div
        key={cell.label}
        className="border-hairline tablet:border-r tablet:px-4 tablet:first:pl-0 tablet:last:border-r-0 flex min-h-26 min-w-0 flex-col justify-between gap-3 border-b py-3"
      >
        <span className="text-caption text-contrast-60">{cell.label}</span>
        <span className="text-number-32 break-words tabular-nums">{cell.value}</span>
      </div>
    ))}
  </div>
)

import type {ReactNode} from 'react'

export const TH =
  'text-label text-contrast-60 border-hairline border-b px-3 py-3 text-left font-medium whitespace-nowrap'

export const TH_NUM = `${TH} text-right`

export const TD = 'text-body border-hairline border-b px-3 py-3 align-middle'

export const TD_NUM = `${TD} text-right tabular-nums whitespace-nowrap`

export const TableBox = ({label, children}: {label: string; children: ReactNode}) => (
  <div role="region" aria-label={label} tabIndex={0} className="bg-plate max-w-full overflow-x-auto">
    <table className="w-full min-w-[36rem] border-collapse">{children}</table>
  </div>
)

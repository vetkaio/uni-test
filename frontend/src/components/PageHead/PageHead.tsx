import type {ReactNode} from 'react'

export const PageHead = ({title, lead, actions}: {title: string; lead?: string; actions?: ReactNode}) => (
  <header className="flex flex-wrap items-end justify-between gap-4">
    <div className="flex min-w-0 flex-col gap-2">
      <h1 className="text-hero break-words">{title}</h1>
      {lead === undefined ? null : <p className="text-body text-contrast-60">{lead}</p>}
    </div>
    {actions === undefined ? null : <div className="flex flex-wrap gap-2">{actions}</div>}
  </header>
)

import type {ReactNode} from 'react'

type SectionProps = {title: string; lead?: string; actions?: ReactNode; children: ReactNode}

export const Section = ({title, lead, actions, children}: SectionProps) => (
  <section className="flex min-w-0 flex-col gap-4">
    <div className="flex flex-wrap items-end justify-between gap-3">
      <div className="flex min-w-0 flex-col gap-1">
        <h2 className="text-group-label">{title}</h2>
        {lead === undefined ? null : <p className="text-note text-contrast-60">{lead}</p>}
      </div>
      {actions}
    </div>
    {children}
  </section>
)

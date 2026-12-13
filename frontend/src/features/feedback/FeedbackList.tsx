import type {ReactNode} from 'react'
import type {Feedback} from '@/lib/api/types'
import {formatMoment} from '@/lib/format'
import {ru} from '@/texts/ru'

export const FeedbackList = ({items, extra}: {items: readonly Feedback[]; extra?: (item: Feedback) => ReactNode}) => (
  <ul className="flex flex-col gap-3">
    {items.map((item) => (
      <li key={item.id} className="bg-plate flex flex-col gap-2 p-4">
        <div className="flex flex-wrap items-baseline justify-between gap-2">
          <span className="text-row-title">{item.topic}</span>
          <span className="text-caption text-contrast-60">
            {ru.feedback.statuses[item.status]} · {formatMoment(item.created_at)}
          </span>
        </div>
        <span className="text-caption text-contrast-60">{ru.feedback.from(item.author.name, item.author.email)}</span>
        <p className="text-body whitespace-pre-wrap">{item.message}</p>
        <div className="border-hairline border-t pt-2">
          <span className="text-label text-contrast-60">{ru.feedback.answer}</span>
          <p className="text-body whitespace-pre-wrap">{item.answer ?? ru.feedback.noAnswer}</p>
        </div>
        {extra?.(item)}
      </li>
    ))}
  </ul>
)

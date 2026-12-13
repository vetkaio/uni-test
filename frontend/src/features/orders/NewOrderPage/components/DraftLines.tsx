import {Minus, Plus} from 'lucide-react'
import {Button} from '@/components/Button/Button'
import {Empty} from '@/components/LoadState/LoadState'
import {draftTotal, lineAmount, type DraftLine} from '@/features/orders/NewOrderPage/logic/draft'
import {ru} from '@/texts/ru'

type DraftLinesProps = {
  lines: readonly DraftLine[]
  money: (minor: number) => string
  onMore: (line: DraftLine) => void
  onLess: (line: DraftLine) => void
}

export const DraftLines = ({lines, money, onMore, onLess}: DraftLinesProps) => (
  <div className="flex flex-col gap-3">
    {lines.length === 0 ? (
      <Empty text={ru.draft.empty} />
    ) : (
      <ul className="border-hairline border-t">
        {lines.map((line) => (
          <li key={line.item_id} className="border-hairline flex min-h-14 items-center gap-3 border-b py-2">
            <span className="text-row-title min-w-0 flex-1">{line.name}</span>
            <Button
              label={ru.draft.less(line.name)}
              icon={Minus}
              iconOnly
              size="small"
              onClick={() => {
                onLess(line)
              }}
            />
            <span className="text-row-title w-6 text-center tabular-nums">{line.qty}</span>
            <Button
              label={ru.draft.more(line.name)}
              icon={Plus}
              iconOnly
              size="small"
              onClick={() => {
                onMore(line)
              }}
            />
            <span className="text-row-small w-28 text-right tabular-nums">{money(lineAmount(line))}</span>
          </li>
        ))}
      </ul>
    )}
    <div className="flex items-baseline justify-between gap-4">
      <span className="text-section">{ru.draft.total}</span>
      <span className="text-number-24 tabular-nums">{money(draftTotal(lines))}</span>
    </div>
  </div>
)

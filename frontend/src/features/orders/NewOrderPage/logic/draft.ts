export type DraftLine = {item_id: number; name: string; price_cents: number; qty: number}

export const addOne = (lines: readonly DraftLine[], item: Omit<DraftLine, 'qty'>): DraftLine[] =>
  lines.some((line) => line.item_id === item.item_id)
    ? lines.map((line) => (line.item_id === item.item_id ? {...line, qty: line.qty + 1} : line))
    : [...lines, {...item, qty: 1}]

export const removeOne = (lines: readonly DraftLine[], itemId: number): DraftLine[] =>
  lines.flatMap((line) => {
    if (line.item_id !== itemId) return [line]
    return line.qty > 1 ? [{...line, qty: line.qty - 1}] : []
  })

export const lineAmount = (line: DraftLine) => line.price_cents * line.qty

export const draftTotal = (lines: readonly DraftLine[]) => lines.reduce((sum, line) => sum + lineAmount(line), 0)

export const parseTable = (text: string): number | null => {
  if (!/^\d+$/.test(text.trim())) return null
  const value = Number(text.trim())
  return value > 0 && Number.isSafeInteger(value) ? value : null
}

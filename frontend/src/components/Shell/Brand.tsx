import {ru} from '@/texts/ru'

export const Brand = () => (
  <div className="flex flex-col gap-1 px-4 pt-6 pb-4">
    <span className="text-sheet-title">{ru.product}</span>
    <span className="text-caption text-contrast-60">{ru.productLine}</span>
  </div>
)

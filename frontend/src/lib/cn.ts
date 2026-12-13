import {extendTailwindMerge} from 'tailwind-merge'

const merge = extendTailwindMerge({
  extend: {
    classGroups: {
      'font-size': [
        {
          text: [
            'number-48',
            'number-32',
            'number-24',
            'number-20',
            'hero',
            'sheet-title',
            'group-label',
            'section',
            'bar-title',
            'tile-value',
            'lead',
            'row-title',
            'action',
            'control',
            'row-small',
            'action-row',
            'body',
            'note',
            'callout',
            'segment',
            'label',
            'caption',
            'micro',
          ],
        },
      ],
    },
  },
})

type ClassValue = string | false | null | undefined | readonly ClassValue[]

const flat = (values: readonly ClassValue[]): string[] =>
  values.flatMap((value) => {
    if (typeof value === 'string') return value === '' ? [] : [value]
    if (Array.isArray(value)) return flat(value as readonly ClassValue[])
    return []
  })

export const cn = (...values: ClassValue[]) => merge(flat(values).join(' '))

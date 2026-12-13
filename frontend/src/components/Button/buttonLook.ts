import {FOCUS_RING} from '@/components/focusRing'
import {cn} from '@/lib/cn'

export type ButtonTone = 'chip' | 'contrast' | 'orange' | 'positive' | 'danger' | 'outline' | 'plain'

export type ButtonSize = 'main' | 'row' | 'small'

const TONES: Record<ButtonTone, string> = {
  chip: 'bg-chip text-contrast',
  contrast: 'bg-contrast text-canvas',
  orange: 'bg-orange text-canvas',
  positive: 'bg-positive text-canvas',
  danger: 'bg-danger text-contrast',
  outline: 'text-contrast border-[1.5px] border-contrast-60',
  plain: 'text-contrast',
}

const SIZES: Record<ButtonSize, string> = {
  main: 'min-h-action-main text-action px-6',
  row: 'min-h-action-row text-action-row px-4',
  small: 'min-h-action-small text-label px-3',
}

const ICON_ONLY: Record<ButtonSize, string> = {
  main: 'size-action-main',
  row: 'size-icon-button',
  small: 'size-action-small',
}

export const buttonLook = (tone: ButtonTone, size: ButtonSize, iconOnly: boolean, disabled: boolean) =>
  cn(
    'inline-flex flex-none items-center justify-center gap-2 rounded-full whitespace-nowrap active:opacity-press',
    FOCUS_RING,
    disabled ? 'bg-hairline text-contrast-60' : TONES[tone],
    iconOnly ? ICON_ONLY[size] : SIZES[size],
  )

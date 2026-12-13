import {FOCUS_RING} from '@/components/focusRing'
import {cn} from '@/lib/cn'

type ToggleSwitchProps = {label: string; on: boolean; disabled?: boolean; onChange: (on: boolean) => void}

export const ToggleSwitch = ({label, on, disabled, onChange}: ToggleSwitchProps) => (
  <button
    type="button"
    role="switch"
    aria-checked={on}
    aria-label={label}
    disabled={disabled}
    onClick={() => {
      onChange(!on)
    }}
    className={cn(
      FOCUS_RING,
      'w-switch-w h-switch-h disabled:opacity-off relative flex shrink-0 rounded-full p-1',
      on ? 'bg-orange justify-end' : 'bg-contrast-20 justify-start',
    )}
  >
    <span aria-hidden className={cn('aspect-square h-full rounded-full', on ? 'bg-canvas' : 'bg-contrast')} />
  </button>
)

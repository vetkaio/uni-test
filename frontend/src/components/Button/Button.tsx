import type {LucideIcon} from 'lucide-react'
import {Link} from 'react-router'
import {buttonLook, type ButtonSize, type ButtonTone} from '@/components/Button/buttonLook'
import {cn} from '@/lib/cn'

type ButtonProps = {
  label: string
  tone?: ButtonTone
  size?: ButtonSize
  icon?: LucideIcon
  iconOnly?: boolean
  disabled?: boolean
  busy?: boolean
  wide?: boolean
  type?: 'button' | 'submit'
  to?: string
  onClick?: () => void
}

const ICON_SIZE: Record<ButtonSize, number> = {main: 22, row: 20, small: 16}

export const Button = (props: ButtonProps) => {
  const {label, tone = 'chip', size = 'row', icon: Icon, iconOnly = false, disabled = false, busy = false} = props
  const look = cn(buttonLook(tone, size, iconOnly, disabled), props.wide === true && 'w-full', busy && 'opacity-busy')
  const content = (
    <>
      {Icon === undefined ? null : <Icon aria-hidden size={ICON_SIZE[size]} strokeWidth={2} />}
      {iconOnly ? null : <span>{label}</span>}
    </>
  )
  if (props.to !== undefined && !disabled)
    return (
      <Link to={props.to} className={look} aria-label={iconOnly ? label : undefined} onClick={props.onClick}>
        {content}
      </Link>
    )
  return (
    <button
      type={props.type ?? 'button'}
      className={look}
      disabled={disabled}
      aria-busy={busy}
      aria-label={iconOnly ? label : undefined}
      title={iconOnly ? label : undefined}
      onClick={busy ? undefined : props.onClick}
    >
      {content}
    </button>
  )
}

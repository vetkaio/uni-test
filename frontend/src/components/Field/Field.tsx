import {useId, type ReactNode} from 'react'

type FieldProps = {
  label: string
  hint?: string
  error?: string
  children: (control: {id: string; 'aria-describedby'?: string; 'aria-invalid'?: true}) => ReactNode
}

export const Field = ({label, hint, error, children}: FieldProps) => {
  const id = useId()
  const notes = [...(hint === undefined ? [] : [`${id}-hint`]), ...(error === undefined ? [] : [`${id}-error`])]
  return (
    <div className="flex min-w-0 flex-col gap-2">
      <label htmlFor={id} className="text-label text-contrast-60">
        {label}
      </label>
      {children({
        id,
        ...(notes.length === 0 ? {} : {'aria-describedby': notes.join(' ')}),
        ...(error === undefined ? {} : {'aria-invalid': true as const}),
      })}
      {hint === undefined ? null : (
        <span id={`${id}-hint`} className="text-caption text-contrast-60">
          {hint}
        </span>
      )}
      {error === undefined ? null : (
        <p id={`${id}-error`} role="status" className="text-callout bg-danger text-contrast px-3 py-2">
          {error}
        </p>
      )}
    </div>
  )
}

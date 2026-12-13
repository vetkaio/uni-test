import {ChevronDown} from 'lucide-react'
import {Field} from '@/components/Field/Field'
import {FIELD_BOX, FIELD_TEXT} from '@/components/Field/fieldLook'

type SelectFieldProps<T extends string> = {
  label: string
  value: T | ''
  options: readonly {value: T; label: string}[]
  onChange: (value: T) => void
  placeholder?: string
  disabled?: boolean
}

export const SelectField = <T extends string>(props: SelectFieldProps<T>) => {
  const {label, value, options, onChange, placeholder, disabled} = props
  return (
    <Field label={label}>
      {(control) => (
        <span className={`${FIELD_BOX} relative`}>
          <select
            {...control}
            value={value}
            disabled={disabled}
            onChange={(event) => {
              const picked = options.find((option) => option.value === event.target.value)
              if (picked !== undefined) onChange(picked.value)
            }}
            className={`${FIELD_TEXT} h-field-h appearance-none pr-8`}
          >
            {placeholder === undefined ? null : (
              <option value="" disabled>
                {placeholder}
              </option>
            )}
            {options.map((option) => (
              <option key={option.value} value={option.value} className="bg-plate">
                {option.label}
              </option>
            ))}
          </select>
          <ChevronDown aria-hidden size={18} className="text-contrast pointer-events-none absolute right-4" />
        </span>
      )}
    </Field>
  )
}

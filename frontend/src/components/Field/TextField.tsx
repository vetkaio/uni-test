import {Field} from '@/components/Field/Field'
import {FIELD_BOX, FIELD_TEXT} from '@/components/Field/fieldLook'

type TextFieldProps = {
  label: string
  value: string
  onChange: (value: string) => void
  type?: 'text' | 'email' | 'password' | 'date' | 'number'
  hint?: string
  error?: string
  suffix?: string
  required?: boolean
  autoComplete?: string
  inputMode?: 'numeric' | 'decimal' | 'text' | 'email'
  min?: string
  max?: string
  disabled?: boolean
}

export const TextField = ({label, hint, error, suffix, onChange, ...input}: TextFieldProps) => (
  <Field label={label} hint={hint} error={error}>
    {(control) => (
      <span className={FIELD_BOX}>
        <input
          {...control}
          {...input}
          onChange={(event) => {
            onChange(event.target.value)
          }}
          className={`${FIELD_TEXT} h-field-h`}
        />
        {suffix === undefined ? null : <span className="text-body text-contrast-60 flex-none">{suffix}</span>}
      </span>
    )}
  </Field>
)

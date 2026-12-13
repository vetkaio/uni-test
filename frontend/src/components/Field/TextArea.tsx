import {Field} from '@/components/Field/Field'

type TextAreaProps = {
  label: string
  value: string
  onChange: (value: string) => void
  rows?: number
  required?: boolean
}

export const TextArea = ({label, value, onChange, rows = 4, required}: TextAreaProps) => (
  <Field label={label}>
    {(control) => (
      <textarea
        {...control}
        value={value}
        rows={rows}
        required={required}
        onChange={(event) => {
          onChange(event.target.value)
        }}
        className="bg-plate text-control text-contrast placeholder:text-contrast-40 focus:outline-contrast-20 resize-y px-4 py-3 outline-none focus:outline-2 focus:outline-offset-2"
      />
    )}
  </Field>
)

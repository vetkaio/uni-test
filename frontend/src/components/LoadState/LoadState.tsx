import {Button} from '@/components/Button/Button'
import {Callout} from '@/components/Callout/Callout'
import {ru} from '@/texts/ru'

export const Loading = () => (
  <p role="status" className="text-body text-contrast-60 py-6">
    {ru.common.loading}
  </p>
)

export const LoadError = ({error, onRetry}: {error: Error; onRetry: () => void}) => (
  <Callout tone="refused" text={error.message}>
    <div>
      <Button label={ru.common.retry} tone="contrast" size="small" onClick={onRetry} />
    </div>
  </Callout>
)

export const Empty = ({text}: {text: string}) => <p className="text-body text-contrast-60 bg-plate px-4 py-6">{text}</p>

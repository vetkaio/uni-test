import {Button} from '@/components/Button/Button'
import {PageHead} from '@/components/PageHead/PageHead'
import {ru} from '@/texts/ru'

export const NoAccessPage = () => (
  <>
    <PageHead title={ru.errors.noAccessTitle} lead={ru.errors.noAccessText} />
    <div>
      <Button label={ru.errors.toHome} tone="contrast" to="/" />
    </div>
  </>
)

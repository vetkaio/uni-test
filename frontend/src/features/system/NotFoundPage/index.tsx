import {Button} from '@/components/Button/Button'
import {PageHead} from '@/components/PageHead/PageHead'
import {ru} from '@/texts/ru'

export const NotFoundPage = () => (
  <>
    <PageHead title={ru.nav.notFound} lead={ru.errors.notFoundText} />
    <div>
      <Button label={ru.errors.toHome} tone="contrast" to="/" />
    </div>
  </>
)

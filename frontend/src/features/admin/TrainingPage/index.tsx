import {PageHead} from '@/components/PageHead/PageHead'
import {Button} from '@/components/Button/Button'
import {TrainPanel} from '@/features/admin/TrainingPage/components/TrainPanel'
import {ru} from '@/texts/ru'

export const TrainingPage = () => (
  <>
    <PageHead
      title={ru.nav.training}
      lead={ru.training.lead}
      actions={<Button label={ru.nav.model} to="/forecast/model" />}
    />
    <TrainPanel />
  </>
)

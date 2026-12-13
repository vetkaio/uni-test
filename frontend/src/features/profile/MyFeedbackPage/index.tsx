import {MessageSquare} from 'lucide-react'
import {Button} from '@/components/Button/Button'
import {Empty, LoadError, Loading} from '@/components/LoadState/LoadState'
import {PageHead} from '@/components/PageHead/PageHead'
import {FeedbackList} from '@/features/feedback/FeedbackList'
import {useMyFeedback} from '@/hooks/useFeedback'
import {ru} from '@/texts/ru'

export const MyFeedbackPage = () => {
  const {feedback, error, retry} = useMyFeedback()
  return (
    <>
      <PageHead
        title={ru.nav.myFeedback}
        lead={ru.feedback.mineLead}
        actions={<Button label={ru.feedback.write} tone="orange" icon={MessageSquare} to="/feedback" />}
      />
      {error === undefined ? null : <LoadError error={error} onRetry={retry} />}
      {feedback === undefined ? (
        error === undefined ? (
          <Loading />
        ) : null
      ) : feedback.length === 0 ? (
        <Empty text={ru.feedback.mineEmpty} />
      ) : (
        <FeedbackList items={feedback} />
      )}
    </>
  )
}

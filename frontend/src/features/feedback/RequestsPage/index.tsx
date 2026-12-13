import {Empty, LoadError, Loading} from '@/components/LoadState/LoadState'
import {PageHead} from '@/components/PageHead/PageHead'
import {FeedbackList} from '@/features/feedback/FeedbackList'
import {AnswerForm} from '@/features/feedback/RequestsPage/components/AnswerForm'
import {useAllFeedback} from '@/hooks/useFeedback'
import {ru} from '@/texts/ru'

export const RequestsPage = () => {
  const {feedback, error, retry, answer} = useAllFeedback()
  return (
    <>
      <PageHead title={ru.nav.requests} />
      {error === undefined ? null : <LoadError error={error} onRetry={retry} />}
      {feedback === undefined ? (
        error === undefined ? (
          <Loading />
        ) : null
      ) : feedback.length === 0 ? (
        <Empty text={ru.feedback.allEmpty} />
      ) : (
        <FeedbackList
          items={feedback}
          extra={(item) => (item.status === 'new' ? <AnswerForm onAnswer={(text) => answer(item.id, text)} /> : null)}
        />
      )}
    </>
  )
}

import {useState} from 'react'
import {Button} from '@/components/Button/Button'
import {TextArea} from '@/components/Field/TextArea'
import {useAction} from '@/hooks/useAction'
import {ru} from '@/texts/ru'

export const AnswerForm = ({onAnswer}: {onAnswer: (answer: string) => Promise<void>}) => {
  const [answer, setAnswer] = useState('')
  const {busy, run} = useAction()
  return (
    <form
      className="flex flex-col gap-3"
      onSubmit={(event) => {
        event.preventDefault()
        void run(() => onAnswer(answer.trim()), ru.feedback.answered)
      }}
    >
      <TextArea label={ru.feedback.answer} value={answer} onChange={setAnswer} rows={3} required />
      <div>
        <Button label={ru.feedback.answerSend} tone="contrast" type="submit" busy={busy} />
      </div>
    </form>
  )
}

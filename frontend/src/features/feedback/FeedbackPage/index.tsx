import {useState} from 'react'
import {useViewerUser} from '@/app/userContext'
import {Button} from '@/components/Button/Button'
import {TextArea} from '@/components/Field/TextArea'
import {TextField} from '@/components/Field/TextField'
import {PageHead} from '@/components/PageHead/PageHead'
import {useAction} from '@/hooks/useAction'
import {useSendFeedback} from '@/hooks/useFeedback'
import {ru} from '@/texts/ru'

export const FeedbackPage = () => {
  const signed = useViewerUser() !== null
  const send = useSendFeedback()
  const {busy, run} = useAction()
  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [topic, setTopic] = useState('')
  const [message, setMessage] = useState('')
  return (
    <>
      <PageHead
        title={ru.nav.feedback}
        lead={ru.feedback.lead}
        actions={signed ? <Button label={ru.nav.myFeedback} to="/profile/feedback" /> : undefined}
      />
      <form
        className="flex max-w-xl flex-col gap-4"
        onSubmit={(event) => {
          event.preventDefault()
          const body = {topic: topic.trim(), message: message.trim()}
          void run(
            () => send(signed ? body : {...body, name: name.trim(), email: email.trim()}),
            ru.feedback.sent,
          ).then((done) => {
            if (!done) return
            setTopic('')
            setMessage('')
          })
        }}
      >
        {signed ? null : (
          <>
            <TextField label={ru.guestFeedback.name} value={name} onChange={setName} autoComplete="name" required />
            <TextField
              label={ru.guestFeedback.email}
              type="email"
              value={email}
              onChange={setEmail}
              autoComplete="email"
              required
            />
          </>
        )}
        <TextField label={ru.feedback.topic} value={topic} onChange={setTopic} required />
        <TextArea label={ru.feedback.message} value={message} onChange={setMessage} required />
        <p className="text-caption text-contrast-60">
          {signed ? ru.guestFeedback.signedHint : ru.guestFeedback.guestHint}
        </p>
        <div>
          <Button label={ru.feedback.send} tone="orange" type="submit" busy={busy} />
        </div>
      </form>
    </>
  )
}

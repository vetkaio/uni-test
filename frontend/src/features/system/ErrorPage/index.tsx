import {isRouteErrorResponse, useRouteError} from 'react-router'
import {Button} from '@/components/Button/Button'
import {PageHead} from '@/components/PageHead/PageHead'
import {ru} from '@/texts/ru'

export const ErrorPage = () => {
  const error = useRouteError()
  const missing = isRouteErrorResponse(error) && error.status === 404
  return (
    <main className="bg-canvas text-contrast flex min-h-svh items-center justify-center px-4 py-8">
      <div className="flex w-full max-w-md flex-col gap-6">
        <PageHead
          title={missing ? ru.nav.notFound : ru.errors.crashTitle}
          lead={missing ? ru.errors.notFoundText : ru.errors.crashText}
        />
        <div className="flex flex-wrap gap-2">
          {missing ? null : (
            <Button
              label={ru.errors.reload}
              tone="contrast"
              onClick={() => {
                window.location.reload()
              }}
            />
          )}
          <a
            href="/"
            className="bg-chip text-contrast text-action-row min-h-action-row focus-visible:outline-orange inline-flex items-center rounded-full px-4 focus-visible:outline-2 focus-visible:outline-offset-2"
          >
            {ru.errors.toHome}
          </a>
        </div>
      </div>
    </main>
  )
}

import {StrictMode} from 'react'
import {createRoot} from 'react-dom/client'
import {RouterProvider} from 'react-router'
import {SWRConfig} from 'swr'
import {ToastProvider} from '@/components/Toast/ToastProvider'
import {router} from '@/router/router'
import '@/styles/app.css'

const root = document.getElementById('root')
if (root === null) throw new Error('Нет элемента #root')

createRoot(root).render(
  <StrictMode>
    <SWRConfig value={{shouldRetryOnError: false, revalidateOnFocus: true}}>
      <ToastProvider>
        <RouterProvider router={router} />
      </ToastProvider>
    </SWRConfig>
  </StrictMode>,
)

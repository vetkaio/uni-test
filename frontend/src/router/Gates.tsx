import type {ReactNode} from 'react'
import {Navigate, Outlet, useLocation} from 'react-router'
import {viewerOf, type Viewer} from '@/app/roles'
import {PassportContext, UserContext, useViewerUser} from '@/app/userContext'
import {LoadError, Loading} from '@/components/LoadState/LoadState'
import {Shell} from '@/components/Shell/Shell'
import {useData} from '@/hooks/useData'
import {useMe} from '@/hooks/useMe'
import {NoAccessPage} from '@/features/system/NoAccessPage'

export const Root = () => {
  const {me, error, retry} = useMe()
  if (me === undefined)
    return <div className="p-6">{error === undefined ? <Loading /> : <LoadError error={error} onRetry={retry} />}</div>
  return (
    <UserContext value={me}>
      <Shell>
        <DataGate />
      </Shell>
    </UserContext>
  )
}

const DataGate = () => {
  const {passport, error, retry} = useData()
  if (passport === undefined) return error === undefined ? <Loading /> : <LoadError error={error} onRetry={retry} />
  return (
    <PassportContext value={passport}>
      {error === undefined ? null : <LoadError error={error} onRetry={retry} />}
      <Outlet />
    </PassportContext>
  )
}

export const Allowed = ({roles, children}: {roles: readonly Viewer[]; children: ReactNode}) => {
  const user = useViewerUser()
  const {pathname} = useLocation()
  const viewer = viewerOf(user)
  if (roles.includes(viewer)) return children
  if (viewer === 'guest') return <Navigate to="/login" replace state={{from: pathname}} />
  return <NoAccessPage />
}

export const GuestOnly = ({children}: {children: ReactNode}) => {
  const user = useViewerUser()
  const location = useLocation()
  if (user === null) return children
  const from: unknown = location.state
  const back =
    typeof from === 'object' && from !== null && 'from' in from && typeof from.from === 'string'
      ? from.from
      : '/dashboard'
  return <Navigate to={back} replace />
}

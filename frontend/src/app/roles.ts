import type {Role, User} from '@/lib/api/types'

export type Viewer = Role | 'guest'

export const ALL: readonly Viewer[] = ['guest', 'admin', 'manager', 'waiter']

export const SIGNED: readonly Viewer[] = ['admin', 'manager', 'waiter']

export const BOSSES: readonly Viewer[] = ['admin', 'manager']

export const ADMIN: readonly Viewer[] = ['admin']

export const viewerOf = (user: User | null): Viewer => (user === null ? 'guest' : user.role)

export const canManage = (viewer: Viewer) => viewer === 'admin' || viewer === 'manager'

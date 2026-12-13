import {createContext, use} from 'react'
import type {DataPassport, User} from '@/lib/api/types'

export const UserContext = createContext<User | null>(null)

export const PassportContext = createContext<DataPassport | null>(null)

export const useViewerUser = () => use(UserContext)

export const useUser = () => {
  const user = use(UserContext)
  if (user === null) throw new Error('useUser вне входа')
  return user
}

export const usePassport = () => {
  const passport = use(PassportContext)
  if (passport === null) throw new Error('usePassport вне загрузки данных')
  return passport
}

import type {ReactNode} from 'react'
import {SystemPage} from '@/features/admin/SystemPage'
import {TeamPage} from '@/features/admin/TeamPage'
import {TrainingPage} from '@/features/admin/TrainingPage'
import {UsersPage} from '@/features/admin/UsersPage'
import {FeedbackPage} from '@/features/feedback/FeedbackPage'
import {RequestsPage} from '@/features/feedback/RequestsPage'
import {DocumentsPage} from '@/features/files/DocumentsPage'
import {UploadsPage} from '@/features/files/UploadsPage'
import {AboutPage} from '@/features/info/AboutPage'
import {HelpPage} from '@/features/info/HelpPage'
import {MethodPage} from '@/features/info/MethodPage'
import {MyFeedbackPage} from '@/features/profile/MyFeedbackPage'
import {MyOrdersPage} from '@/features/profile/MyOrdersPage'
import {PasswordPage} from '@/features/profile/PasswordPage'
import {ProfilePage} from '@/features/profile/ProfilePage'

export const PAGES_MORE: readonly (readonly [string, ReactNode])[] = [
  ['/method', <MethodPage key="method" />],
  ['/help', <HelpPage key="help" />],
  ['/about', <AboutPage key="about" />],
  ['/feedback', <FeedbackPage key="feedback" />],
  ['/documents', <DocumentsPage key="documents" />],
  ['/requests', <RequestsPage key="requests" />],
  ['/profile', <ProfilePage key="profile" />],
  ['/profile/orders', <MyOrdersPage key="my-orders" />],
  ['/profile/feedback', <MyFeedbackPage key="my-feedback" />],
  ['/profile/password', <PasswordPage key="password" />],
  ['/admin/users', <UsersPage key="users" />],
  ['/admin/team', <TeamPage key="team" />],
  ['/admin/training', <TrainingPage key="training" />],
  ['/admin/uploads', <UploadsPage key="uploads" />],
  ['/admin/system', <SystemPage key="system" />],
]

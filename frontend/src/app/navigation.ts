import {
  BarChart3,
  BrainCircuit,
  ClipboardList,
  Activity,
  Database,
  FileText,
  Home,
  GraduationCap,
  Info,
  KeyRound,
  LayoutDashboard,
  LifeBuoy,
  Mail,
  MessageSquare,
  MessagesSquare,
  PlusCircle,
  ReceiptText,
  Sigma,
  TrendingUp,
  Upload,
  User,
  UserCheck,
  Users,
  UtensilsCrossed,
  type LucideIcon,
} from 'lucide-react'
import {ADMIN, ALL, BOSSES, SIGNED, type Viewer} from '@/app/roles'
import {ru} from '@/texts/ru'

export type NavGroup = 'cabinet' | 'work' | 'admin' | 'site'

export type NavItem = {path: string; title: string; icon: LucideIcon; roles: readonly Viewer[]; group: NavGroup}

export const GROUPS: readonly {id: NavGroup; title: string}[] = [
  {id: 'cabinet', title: ru.groups.cabinet},
  {id: 'work', title: ru.groups.work},
  {id: 'admin', title: ru.groups.admin},
  {id: 'site', title: ru.groups.site},
]

export const NAV: readonly NavItem[] = [
  {path: '/dashboard', title: ru.nav.dashboard, icon: LayoutDashboard, roles: SIGNED, group: 'cabinet'},
  {path: '/profile', title: ru.nav.profile, icon: User, roles: SIGNED, group: 'cabinet'},
  {path: '/profile/orders', title: ru.nav.myOrders, icon: ReceiptText, roles: SIGNED, group: 'cabinet'},
  {path: '/profile/feedback', title: ru.nav.myFeedback, icon: Mail, roles: SIGNED, group: 'cabinet'},
  {path: '/profile/password', title: ru.nav.password, icon: KeyRound, roles: SIGNED, group: 'cabinet'},
  {path: '/orders', title: ru.nav.orders, icon: ClipboardList, roles: SIGNED, group: 'work'},
  {path: '/orders/new', title: ru.nav.newOrder, icon: PlusCircle, roles: SIGNED, group: 'work'},
  {path: '/reports', title: ru.nav.reports, icon: BarChart3, roles: BOSSES, group: 'work'},
  {path: '/documents', title: ru.nav.documents, icon: FileText, roles: BOSSES, group: 'work'},
  {path: '/requests', title: ru.nav.requests, icon: MessagesSquare, roles: BOSSES, group: 'work'},
  {path: '/admin/users', title: ru.nav.users, icon: Users, roles: ADMIN, group: 'admin'},
  {path: '/admin/team', title: ru.nav.team, icon: UserCheck, roles: ADMIN, group: 'admin'},
  {path: '/admin/training', title: ru.nav.training, icon: GraduationCap, roles: ADMIN, group: 'admin'},
  {path: '/admin/uploads', title: ru.nav.uploads, icon: Upload, roles: ADMIN, group: 'admin'},
  {path: '/admin/system', title: ru.nav.system, icon: Activity, roles: ADMIN, group: 'admin'},
  {path: '/', title: ru.nav.home, icon: Home, roles: ALL, group: 'site'},
  {path: '/menu', title: ru.nav.menu, icon: UtensilsCrossed, roles: ALL, group: 'site'},
  {path: '/forecast', title: ru.nav.forecast, icon: TrendingUp, roles: ALL, group: 'site'},
  {path: '/forecast/model', title: ru.nav.model, icon: BrainCircuit, roles: ALL, group: 'site'},
  {path: '/data', title: ru.nav.data, icon: Database, roles: ALL, group: 'site'},
  {path: '/method', title: ru.nav.method, icon: Sigma, roles: ALL, group: 'site'},
  {path: '/help', title: ru.nav.help, icon: LifeBuoy, roles: ALL, group: 'site'},
  {path: '/feedback', title: ru.nav.feedback, icon: MessageSquare, roles: ALL, group: 'site'},
  {path: '/about', title: ru.nav.about, icon: Info, roles: ALL, group: 'site'},
]

export const OUTSIDE_MENU: Readonly<Record<string, string>> = {
  '/login': ru.nav.login,
  '/register': ru.nav.register,
}

export const menuFor = (viewer: Viewer) => NAV.filter((item) => item.roles.includes(viewer))

export const rolesOf = (path: string): readonly Viewer[] => {
  const item = NAV.find((entry) => entry.path === path)
  if (item === undefined) throw new Error(`Раздел ${path} не описан в меню`)
  return item.roles
}

export const activePath = (pathname: string, items: readonly NavItem[]) =>
  items
    .filter((item) => pathname === item.path || (item.path !== '/' && pathname.startsWith(`${item.path}/`)))
    .reduce<string | undefined>(
      (best, item) => (best === undefined || item.path.length > best.length ? item.path : best),
      undefined,
    )

import {createBrowserRouter, type RouteObject} from 'react-router'
import {rolesOf} from '@/app/navigation'
import {SIGNED} from '@/app/roles'
import {LoginPage} from '@/features/auth/LoginPage'
import {RegisterPage} from '@/features/auth/RegisterPage'
import {DataPage} from '@/features/data/DataPage'
import {ForecastPage} from '@/features/forecast/ForecastPage'
import {ModelPage} from '@/features/forecast/ModelPage'
import {DashboardPage} from '@/features/home/DashboardPage'
import {HomePage} from '@/features/home/HomePage'
import {MenuItemPage} from '@/features/menu/MenuItemPage'
import {MenuPage} from '@/features/menu/MenuPage'
import {NewOrderPage} from '@/features/orders/NewOrderPage'
import {OrderPage} from '@/features/orders/OrderPage'
import {OrdersPage} from '@/features/orders/OrdersPage'
import {ReportsPage} from '@/features/reports/ReportsPage'
import {ErrorPage} from '@/features/system/ErrorPage'
import {NotFoundPage} from '@/features/system/NotFoundPage'
import {PAGES_MORE} from '@/router/pagesMore'
import {Allowed, GuestOnly, Root} from '@/router/Gates'

const guarded = (path: string, element: React.ReactNode, roles = rolesOf(path)): RouteObject => ({
  path,
  element: <Allowed roles={roles}>{element}</Allowed>,
})

export const router = createBrowserRouter([
  {
    element: <Root />,
    errorElement: <ErrorPage />,
    children: [
      guarded('/', <HomePage />),
      guarded('/dashboard', <DashboardPage />),
      guarded('/orders', <OrdersPage />),
      guarded('/orders/new', <NewOrderPage />),
      guarded('/orders/:id', <OrderPage />, SIGNED),
      guarded('/menu', <MenuPage />),
      guarded('/menu/:itemId', <MenuItemPage />, rolesOf('/menu')),
      guarded('/reports', <ReportsPage />),
      guarded('/forecast', <ForecastPage />),
      guarded('/forecast/model', <ModelPage />),
      guarded('/data', <DataPage />),
      ...PAGES_MORE.map(([path, element]) => guarded(path, element)),
      {
        path: '/login',
        element: (
          <GuestOnly>
            <LoginPage />
          </GuestOnly>
        ),
      },
      {
        path: '/register',
        element: (
          <GuestOnly>
            <RegisterPage />
          </GuestOnly>
        ),
      },
      {path: '*', element: <NotFoundPage />},
    ],
  },
])

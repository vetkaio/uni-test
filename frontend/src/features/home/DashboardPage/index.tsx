import {ClipboardList, PlusCircle} from 'lucide-react'
import {canManage, viewerOf} from '@/app/roles'
import {useUser} from '@/app/userContext'
import {Button} from '@/components/Button/Button'
import {Kpi} from '@/components/Kpi/Kpi'
import {Empty, LoadError, Loading} from '@/components/LoadState/LoadState'
import {PageHead} from '@/components/PageHead/PageHead'
import {Section} from '@/components/Section/Section'
import {DishList} from '@/features/home/DashboardPage/components/DishList'
import {useDashboard} from '@/hooks/useDashboard'
import {useMoney} from '@/hooks/useMoney'
import {formatDay} from '@/lib/format'
import {ru} from '@/texts/ru'

export const DashboardPage = () => {
  const user = useUser()
  const {money} = useMoney()
  const {dashboard, error, retry} = useDashboard()
  return (
    <>
      <PageHead
        title={ru.home.greeting(user.name)}
        lead={dashboard === undefined ? undefined : ru.home.today(dashboard.today)}
        actions={
          <>
            <Button label={ru.nav.newOrder} tone="orange" icon={PlusCircle} to="/orders/new" />
            <Button label={ru.nav.orders} icon={ClipboardList} to="/orders" />
          </>
        }
      />
      {error === undefined ? null : <LoadError error={error} onRetry={retry} />}
      {dashboard === undefined ? (
        error === undefined ? (
          <Loading />
        ) : null
      ) : (
        <>
          <Kpi
            cells={[
              {label: ru.home.open, value: String(dashboard.open_orders)},
              {label: ru.home.closed, value: String(dashboard.closed_orders)},
              {label: ru.home.revenue, value: money(dashboard.revenue_cents)},
            ]}
          />
          <div className="desktop:grid-cols-2 grid grid-cols-1 gap-8">
            <Section title={ru.home.top}>
              {dashboard.top_items.length === 0 ? (
                <Empty text={ru.home.topEmpty} />
              ) : (
                <DishList dishes={dashboard.top_items} />
              )}
            </Section>
            {canManage(viewerOf(user)) ? (
              <Section
                title={
                  dashboard.forecast_next === null
                    ? ru.home.tomorrow
                    : `${ru.home.tomorrow}: ${formatDay(dashboard.forecast_next.day)}`
                }
              >
                {dashboard.forecast_next === null ? (
                  <Empty text={ru.home.tomorrowEmpty} />
                ) : (
                  <DishList dishes={dashboard.forecast_next.items} />
                )}
              </Section>
            ) : null}
          </div>
        </>
      )}
    </>
  )
}

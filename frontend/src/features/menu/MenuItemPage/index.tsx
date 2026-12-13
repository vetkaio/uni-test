import {useParams} from 'react-router'
import {canManage, viewerOf} from '@/app/roles'
import {useViewerUser} from '@/app/userContext'
import {LoadError, Loading} from '@/components/LoadState/LoadState'
import {PageHead} from '@/components/PageHead/PageHead'
import {ItemEditor} from '@/features/menu/MenuItemPage/components/ItemEditor'
import {useMenu, useMenuItem} from '@/hooks/useMenu'
import {useMoney} from '@/hooks/useMoney'
import {ru} from '@/texts/ru'

export const MenuItemPage = () => {
  const id = Number(useParams().itemId)
  const manage = canManage(viewerOf(useViewerUser()))
  const {item, error, retry} = useMenuItem(id)
  const menu = useMenu()
  const {money} = useMoney()
  if (error !== undefined) return <LoadError error={error} onRetry={retry} />
  if (item === undefined) return <Loading />
  const category = menu.categories?.find((entry) => entry.id === item.category_id)
  const facts: readonly [string, string][] = [
    [ru.menu.price, money(item.price_cents)],
    [ru.menu.category, category === undefined ? `№ ${item.category_id}` : category.name],
    [ru.menu.active, item.is_active ? ru.common.yes : ru.common.no],
    [ru.menu.code, item.code],
  ]
  return (
    <>
      <PageHead title={item.name} lead={manage ? undefined : ru.menu.readOnly} />
      {manage && menu.categories !== undefined ? (
        <ItemEditor
          key={item.id}
          item={item}
          categories={menu.categories}
          onSave={(patch) => menu.updateItem(id, patch)}
        />
      ) : (
        <dl className="border-hairline max-w-xl border-t">
          {facts.map(([label, value]) => (
            <div key={label} className="border-hairline flex justify-between gap-4 border-b py-3">
              <dt className="text-label text-contrast-60">{label}</dt>
              <dd className="text-body text-right">{value}</dd>
            </div>
          ))}
        </dl>
      )}
    </>
  )
}

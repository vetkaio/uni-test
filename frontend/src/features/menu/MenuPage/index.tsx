import {canManage, viewerOf} from '@/app/roles'
import {useViewerUser} from '@/app/userContext'
import {Empty, LoadError, Loading} from '@/components/LoadState/LoadState'
import {PageHead} from '@/components/PageHead/PageHead'
import {AddCategory} from '@/features/menu/MenuPage/components/AddCategory'
import {AddItem} from '@/features/menu/MenuPage/components/AddItem'
import {CategoryBlock} from '@/features/menu/MenuPage/components/CategoryBlock'
import {useAction} from '@/hooks/useAction'
import {useMenu} from '@/hooks/useMenu'
import {useMoney} from '@/hooks/useMoney'
import {ru} from '@/texts/ru'

export const MenuPage = () => {
  const manage = canManage(viewerOf(useViewerUser()))
  const {categories, error, retry, addCategory, addItem, updateItem} = useMenu()
  const {money} = useMoney()
  const {run} = useAction()
  const onSwitch = (id: number, on: boolean) => void run(() => updateItem(id, {is_active: on}), ru.menu.itemSaved)
  return (
    <>
      <PageHead title={ru.nav.menu} />
      {error === undefined ? null : <LoadError error={error} onRetry={retry} />}
      {categories === undefined ? (
        error === undefined ? (
          <Loading />
        ) : null
      ) : (
        <>
          {manage ? (
            <div className="flex flex-col gap-3">
              <AddCategory onAdd={addCategory} />
              {categories.length === 0 ? null : <AddItem categories={categories} onAdd={addItem} />}
            </div>
          ) : null}
          {categories.length === 0 ? <Empty text={ru.menu.empty} /> : null}
          <div className="desktop:grid-cols-2 grid grid-cols-1 gap-x-8 gap-y-10">
            {categories.map((category) => (
              <CategoryBlock
                key={category.id}
                category={category}
                money={money}
                onSwitch={manage ? onSwitch : undefined}
              />
            ))}
          </div>
        </>
      )}
    </>
  )
}

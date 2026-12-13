import {describe, expect, it} from 'vitest'
import {crumbsFor} from '@/app/breadcrumbs'
import {activePath, menuFor, NAV} from '@/app/navigation'
import type {Viewer} from '@/app/roles'

const titles = (viewer: Viewer) => menuFor(viewer).map((item) => item.title)

describe('menuFor', () => {
  it('gives the admin every section, grouped as cabinet, work, admin panel, site', () => {
    expect(titles('admin')).toEqual([
      'Рабочий стол',
      'Профиль',
      'Мои заказы',
      'Мои обращения',
      'Смена пароля',
      'Заказы',
      'Новый заказ',
      'Отчёты',
      'Документы',
      'Обращения',
      'Пользователи',
      'Работа сотрудников',
      'Обучение модели',
      'Загрузка данных',
      'Состояние системы',
      'Главная',
      'Меню',
      'Прогноз спроса',
      'Модель прогноза',
      'Данные',
      'Методика',
      'Справка',
      'Обратная связь',
      'О системе',
    ])
  })
  it('keeps five pages for the admin alone', () => {
    const adminOnly = NAV.filter((item) => item.roles.length === 1 && item.roles[0] === 'admin')
    expect(adminOnly.map((item) => item.path)).toEqual([
      '/admin/users',
      '/admin/team',
      '/admin/training',
      '/admin/uploads',
      '/admin/system',
    ])
    expect(menuFor('manager').filter((item) => item.group === 'admin')).toEqual([])
    expect(menuFor('waiter').filter((item) => item.group === 'admin')).toEqual([])
  })
  it('gives every signed role the five cabinet pages and none to a guest', () => {
    const cabinet = (viewer: Viewer) =>
      menuFor(viewer)
        .filter((item) => item.group === 'cabinet')
        .map((item) => item.path)
    const pages = ['/dashboard', '/profile', '/profile/orders', '/profile/feedback', '/profile/password']
    expect(cabinet('waiter')).toEqual(pages)
    expect(cabinet('manager')).toEqual(pages)
    expect(cabinet('admin')).toEqual(pages)
    expect(cabinet('guest')).toEqual([])
  })
  it('gives the manager the work sections but not the admin panel', () => {
    expect(titles('manager')).toHaveLength(19)
    expect(titles('manager')).toContain('Отчёты')
    expect(titles('manager')).not.toContain('Загрузка данных')
  })
  it('gives the waiter the cabinet, the orders and the public sections', () => {
    expect(titles('waiter')).toEqual([
      'Рабочий стол',
      'Профиль',
      'Мои заказы',
      'Мои обращения',
      'Смена пароля',
      'Заказы',
      'Новый заказ',
      'Главная',
      'Меню',
      'Прогноз спроса',
      'Модель прогноза',
      'Данные',
      'Методика',
      'Справка',
      'Обратная связь',
      'О системе',
    ])
  })
  it('gives an anonymous visitor nine public sections and nothing that needs a session', () => {
    expect(titles('guest')).toEqual([
      'Главная',
      'Меню',
      'Прогноз спроса',
      'Модель прогноза',
      'Данные',
      'Методика',
      'Справка',
      'Обратная связь',
      'О системе',
    ])
  })
})

const labels = (path: string) => crumbsFor(path).map((crumb) => crumb.label)

describe('crumbsFor', () => {
  it('builds the trail of an order', () => {
    expect(crumbsFor('/orders/15')).toEqual([
      {label: 'Главная', to: '/'},
      {label: 'Заказы', to: '/orders'},
      {label: 'Заказ № 15', to: '/orders/15'},
    ])
  })
  it('puts the new order and the model under their parents', () => {
    expect(labels('/orders/new')).toEqual(['Главная', 'Заказы', 'Новый заказ'])
    expect(labels('/forecast/model')).toEqual(['Главная', 'Прогноз спроса', 'Модель прогноза'])
  })
  it('skips a segment that has no page of its own', () => {
    expect(labels('/admin/users')).toEqual(['Главная', 'Пользователи'])
  })
  it('names the public and sign-in pages', () => {
    expect(labels('/data')).toEqual(['Главная', 'Данные'])
    expect(labels('/method')).toEqual(['Главная', 'Методика'])
    expect(labels('/login')).toEqual(['Главная', 'Вход'])
    expect(labels('/register')).toEqual(['Главная', 'Регистрация'])
    expect(labels('/dashboard')).toEqual(['Главная', 'Рабочий стол'])
    expect(labels('/admin/uploads')).toEqual(['Главная', 'Загрузка данных'])
    expect(labels('/profile/password')).toEqual(['Главная', 'Профиль', 'Смена пароля'])
    expect(labels('/documents')).toEqual(['Главная', 'Документы'])
  })
  it('names a dish and tolerates a trailing slash', () => {
    expect(labels('/menu/7/')).toEqual(['Главная', 'Меню', 'Блюдо № 7'])
  })
  it('marks an unknown path as not found', () => {
    expect(labels('/nothing/here')).toEqual(['Главная', 'Страница не найдена'])
    expect(labels('/orders/abc')).toEqual(['Главная', 'Страница не найдена'])
  })
  it('gives the home page the single crumb', () => {
    expect(labels('/')).toEqual(['Главная'])
  })
})

describe('activePath', () => {
  const items = menuFor('admin')
  it('lights the most specific section', () => {
    expect(activePath('/orders/new', items)).toBe('/orders/new')
    expect(activePath('/orders/15', items)).toBe('/orders')
    expect(activePath('/forecast/model', items)).toBe('/forecast/model')
    expect(activePath('/', items)).toBe('/')
  })
  it('lights nothing for an unknown path', () => {
    expect(activePath('/nowhere', items)).toBeUndefined()
  })
})

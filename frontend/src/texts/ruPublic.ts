import {formatDay} from '@/lib/format'

export const ruPublic = {
  landing: {
    title: 'POS System',
    lead: 'Система для кафе: заказы в зале и с собой, меню, отчёты о выручке и прогноз спроса на блюда на 7 дней вперёд по настоящим данным продаж.',
    dataTitle: 'Данные, на которых работает прогноз',
    source: 'Источник',
    period: 'Период',
    days: 'Дней',
    dishes: 'Блюд',
    rows: 'Строк продаж',
    accuracyTitle: 'Точность прогноза',
    bestWape: (title: string) => `WAPE лучшей модели — ${title}`,
    sections: 'Разделы',
  },
  data: {
    title: 'Данные',
    lead: 'Паспорт набора данных о продажах, на котором обучена модель и построены отчёты.',
    source: 'Источник',
    license: 'Лицензия',
    currency: 'Валюта',
    period: 'Период',
    range: (from: string, to: string) => `${formatDay(from)} — ${formatDay(to)}`,
    days: 'Дней',
    items: 'Блюд',
    rows: 'Строк продаж',
    daily: 'Продано порций по дням',
    portions: 'Порций',
  },
  modelMissing: 'Модель ещё не обучена',
} as const

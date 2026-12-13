export const ruFiles = {
  uploads: {
    lead: 'Загрузите CSV с колонками day,code,qty: строки заменят продажи этих дней и блюд.',
    file: 'Файл CSV',
    send: 'Загрузить',
    sent: 'Файл загружен',
    pick: 'Выберите файл CSV.',
    list: 'Загруженные файлы',
    empty: 'Файлы ещё не загружали.',
    name: 'Файл',
    rows: 'Строк',
    size: 'Размер',
    who: 'Кто загрузил',
    when: 'Когда',
    download: 'Скачать',
  },
  documents: {
    lead: 'Соберите отчёт о продажах за период или отчёт о прогнозе в xlsx или docx.',
    kind: 'Документ',
    kinds: {sales_report: 'Отчёт о продажах', forecast_report: 'Отчёт о прогнозе'},
    format: 'Формат',
    build: 'Собрать документ',
    built: 'Документ готов',
    list: 'Собранные документы',
    empty: 'Документы ещё не собирали.',
    title: 'Название',
    size: 'Размер',
    who: 'Кто собрал',
    when: 'Когда',
    download: 'Скачать',
  },
  size: (bytes: number) =>
    bytes < 1024
      ? `${bytes} Б`
      : bytes < 1048576
        ? `${(bytes / 1024).toFixed(1).replace('.', ',')} КБ`
        : `${(bytes / 1048576).toFixed(1).replace('.', ',')} МБ`,
} as const

const LOCALE = 'ru-RU'

const count = new Intl.NumberFormat(LOCALE, {maximumFractionDigits: 1})

const decimal = new Intl.NumberFormat(LOCALE, {maximumFractionDigits: 3})

const percent = new Intl.NumberFormat(LOCALE, {style: 'percent', maximumFractionDigits: 1})

const dayLong = new Intl.DateTimeFormat(LOCALE, {day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC'})

const dayShort = new Intl.DateTimeFormat(LOCALE, {day: '2-digit', month: '2-digit', timeZone: 'UTC'})

const weekdayShort = new Intl.DateTimeFormat(LOCALE, {weekday: 'short', timeZone: 'UTC'})

const time = new Intl.DateTimeFormat(LOCALE, {hour: '2-digit', minute: '2-digit'})

const moment = new Intl.DateTimeFormat(LOCALE, {
  day: 'numeric',
  month: 'long',
  year: 'numeric',
  hour: '2-digit',
  minute: '2-digit',
})

const dayDate = (day: string) => new Date(`${day}T00:00:00Z`)

const moneyFormat = (currency: string) => new Intl.NumberFormat(LOCALE, {style: 'currency', currency})

export const minorDigits = (currency: string) => {
  const digits = moneyFormat(currency).resolvedOptions().maximumFractionDigits
  if (digits === undefined) throw new Error(`Нет точности для валюты ${currency}`)
  return digits
}

export const formatMoney = (minor: number, currency: string) =>
  moneyFormat(currency).format(minor / 10 ** minorDigits(currency))

export const formatMoneyShort = (minor: number, currency: string) =>
  new Intl.NumberFormat(LOCALE, {style: 'currency', currency, notation: 'compact', maximumFractionDigits: 1}).format(
    minor / 10 ** minorDigits(currency),
  )

export const currencySign = (currency: string) =>
  moneyFormat(currency)
    .formatToParts(0)
    .find((part) => part.type === 'currency')?.value ?? currency

export const formatCount = (value: number) => count.format(value)

export const formatDecimal = (value: number) => decimal.format(value)

export const formatPercent = (fraction: number) => percent.format(fraction)

export const percentText = (value: number) => percent.format(value / 100)

export const formatDay = (day: string) => dayLong.format(dayDate(day))

export const formatDayShort = (day: string) => dayShort.format(dayDate(day))

export const formatWeekdayShort = (day: string) => weekdayShort.format(dayDate(day))

export const formatTime = (iso: string) => time.format(new Date(iso))

export const formatMoment = (iso: string) => moment.format(new Date(iso))

export const minorToInput = (minor: number, digits: number) => {
  if (digits === 0) return String(minor)
  const scale = 10 ** digits
  const whole = Math.floor(minor / scale)
  const rest = minor % scale
  return rest === 0 ? String(whole) : `${whole},${String(rest).padStart(digits, '0')}`
}

export const parseMoney = (text: string, digits: number): number | null => {
  const clean = text.replace(/[\s\u00a0]/g, '').replace('.', ',')
  const match = new RegExp(digits === 0 ? '^(\\d+)()$' : `^(\\d+)(?:,(\\d{1,${digits}}))?$`).exec(clean)
  if (match === null) return null
  const whole = Number(match[1])
  const part = match[2] === undefined || match[2] === '' ? 0 : Number(match[2].padEnd(digits, '0'))
  return whole * 10 ** digits + part
}

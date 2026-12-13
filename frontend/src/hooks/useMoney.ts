import {usePassport} from '@/app/userContext'
import {currencySign, formatMoney, formatMoneyShort, minorDigits} from '@/lib/format'

export const useMoney = () => {
  const {currency} = usePassport().source
  return {
    money: (minor: number) => formatMoney(minor, currency),
    short: (minor: number) => formatMoneyShort(minor, currency),
    digits: minorDigits(currency),
    sign: currencySign(currency),
  }
}

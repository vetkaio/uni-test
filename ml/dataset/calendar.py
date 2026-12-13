from datetime import date, timedelta

import numpy as np
import pandas as pd

FIXED_HOLIDAYS: frozenset[tuple[int, int]] = frozenset(
    {(1, 1), (5, 1), (5, 8), (7, 14), (8, 15), (11, 1), (11, 11), (12, 25)}
)

EASTER_OFFSETS: tuple[int, ...] = (1, 39, 50)


def easter_sunday(year: int) -> date:
    golden = year % 19
    century, year_of_century = divmod(year, 100)
    leap_century, century_rest = divmod(century, 4)
    correction = (century + 8) // 25
    moon_correction = (century - correction + 1) // 3
    epact = (19 * golden + century - leap_century - moon_correction + 15) % 30
    leap_year, year_rest = divmod(year_of_century, 4)
    weekday_shift = (32 + 2 * century_rest + 2 * leap_year - epact - year_rest) % 7
    late = (golden + 11 * epact + 22 * weekday_shift) // 451
    month, day = divmod(epact + weekday_shift - 7 * late + 114, 31)
    return date(year, month, day + 1)


def movable_holidays(year: int) -> set[date]:
    easter = easter_sunday(year)
    return {easter + timedelta(days=offset) for offset in EASTER_OFFSETS}


def is_holiday(day: date) -> bool:
    return (day.month, day.day) in FIXED_HOLIDAYS or day in movable_holidays(day.year)


def is_pre_holiday(day: date) -> bool:
    return not is_holiday(day) and is_holiday(day + timedelta(days=1))


def holiday_flags(days: pd.DatetimeIndex) -> tuple[np.ndarray, np.ndarray]:
    holiday = np.array([is_holiday(day.date()) for day in days], dtype=bool)
    pre_holiday = np.array([is_pre_holiday(day.date()) for day in days], dtype=bool)
    return holiday, pre_holiday

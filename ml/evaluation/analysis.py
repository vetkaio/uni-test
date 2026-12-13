import numpy as np
import pandas as pd

from ml.features.features import HORIZON

WEEKDAYS = ("Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс")


def errors_by(
    actual: np.ndarray,
    predicted: np.ndarray,
    starts: list[int],
    days: pd.DatetimeIndex,
    codes: list[str],
    closed: np.ndarray,
) -> dict[str, pd.DataFrame]:
    error = np.abs(actual - predicted)
    covered = np.array([start + step for start in starts for step in range(HORIZON)])
    flat_error = error.reshape(len(covered), -1)
    weekday = days[covered].day_of_week.to_numpy()
    by_product = pd.DataFrame(
        {
            "code": codes,
            "mae": flat_error.mean(axis=0),
            "actual_mean": actual.reshape(len(covered), -1).mean(axis=0),
        }
    ).sort_values("mae", ascending=False)
    by_weekday = pd.DataFrame(
        {"weekday": WEEKDAYS, "mae": [flat_error[weekday == day].mean() for day in range(7)]}
    )
    by_horizon = pd.DataFrame(
        {"horizon_day": np.arange(1, HORIZON + 1), "mae": error.mean(axis=(0, 2))}
    )
    shut = closed[covered]
    by_closed = pd.DataFrame(
        {
            "closed": [False, True],
            "days": [int((~shut).sum()), int(shut.sum())],
            "mae": [
                float(flat_error[~shut].mean()) if (~shut).any() else float("nan"),
                float(flat_error[shut].mean()) if shut.any() else float("nan"),
            ],
        }
    )
    return {
        "product": by_product.round(3),
        "weekday": by_weekday.round(3),
        "horizon": by_horizon.round(3),
        "closed": by_closed.round(3),
    }

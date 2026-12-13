import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from ml.features.features import HORIZON, calendar_features
from ml.features.loading import SalesData, load_sales
from ml.model.checkpoint import load_checkpoint
from ml.model.network import Trained, predict

ROOT = Path(__file__).resolve().parents[2]


def future_days(data: SalesData) -> pd.DatetimeIndex:
    return pd.date_range(data.days[-1] + pd.Timedelta(days=1), periods=HORIZON, freq="D")


def extended_calendar(data: SalesData, closed_ahead: np.ndarray) -> np.ndarray:
    days = data.days.append(future_days(data))
    return calendar_features(days, np.concatenate([data.closed, closed_ahead]))


def forecast_frame(trained: Trained, data: SalesData, closed_ahead: np.ndarray) -> pd.DataFrame:
    calendar = extended_calendar(data, closed_ahead)
    qty = predict(trained, data.qty, calendar, [len(data.days)])[0]
    days = future_days(data)
    return pd.DataFrame(
        {
            "day": np.repeat(days.strftime("%Y-%m-%d").to_numpy(), len(data.codes)),
            "code": np.tile(data.codes, HORIZON),
            "qty": np.rint(qty).astype(np.int64).reshape(-1),
        }
    )


def better_model_file() -> str:
    metrics_path = ROOT / "ml" / "artifacts" / "metrics.json"
    if not metrics_path.exists():
        raise FileNotFoundError(
            f"Нет файла {metrics_path}. Обучите модели: .venv/bin/python -m ml.training.train"
        )
    return str(json.loads(metrics_path.read_text(encoding="utf-8"))["better_model"])


def main() -> None:
    parser = argparse.ArgumentParser(description="Прогноз продаж на 7 дней по файлу модели.")
    parser.add_argument("--model", type=Path, help="файл модели; без него — лучшая по проверке")
    parser.add_argument(
        "--closed",
        nargs="*",
        default=[],
        help="дни закрытия из ближайших 7 дней в виде ГГГГ-ММ-ДД; без них заведение работает",
    )
    args = parser.parse_args()
    model_file = args.model or ROOT / better_model_file()
    trained, saved = load_checkpoint(model_file)
    data = load_sales()
    if list(data.codes) != list(saved["codes"]):
        raise ValueError("Товары в данных и в файле модели разные. Обучите модель заново.")
    closed_ahead = future_days(data).isin(pd.DatetimeIndex(args.closed))
    frame = forecast_frame(trained, data, closed_ahead)
    names = dict(zip(data.codes, data.names, strict=True))
    table = frame.assign(name=frame["code"].map(names)).pivot(
        index="name", columns="day", values="qty"
    )
    print(f"Прогноз модели {model_file.name}, штук в день:")
    print(table.loc[data.names].to_string())


if __name__ == "__main__":
    main()

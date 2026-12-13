from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
PREPARE = "Подготовьте данные командой: .venv/bin/python -m ml.dataset.prepare"


@dataclass(frozen=True)
class SalesData:
    days: pd.DatetimeIndex
    codes: list[str]
    names: list[str]
    categories: list[str]
    qty: np.ndarray
    closed: np.ndarray


def load_sales(folder: Path = DATA_DIR) -> SalesData:
    paths = [folder / name for name in ("menu.csv", "sales.csv", "days.csv")]
    for path in paths:
        if not path.exists():
            raise FileNotFoundError(f"Нет файла {path}. {PREPARE}")
    menu = pd.read_csv(paths[0])
    sales = pd.read_csv(paths[1], parse_dates=["day"])
    calendar = pd.read_csv(paths[2], parse_dates=["day"])
    table = sales.pivot(index="day", columns="code", values="qty")
    codes = menu["code"].tolist()
    if set(table.columns) != set(codes):
        raise ValueError(f"Товары в sales.csv не совпадают с menu.csv. {PREPARE}")
    days = pd.date_range(table.index.min(), table.index.max(), freq="D")
    if len(days) != len(table) or bool(table.isna().to_numpy().any()):
        raise ValueError(f"В sales.csv пропущены дни или товары. {PREPARE}")
    closed = calendar.set_index("day")["closed"].reindex(days)
    if bool(closed.isna().any()):
        raise ValueError(f"В days.csv нет части дней из sales.csv. {PREPARE}")
    return SalesData(
        days=days,
        codes=codes,
        names=menu["name"].tolist(),
        categories=menu["category"].tolist(),
        qty=table[codes].to_numpy(dtype=np.float64),
        closed=closed.to_numpy(dtype=bool),
    )

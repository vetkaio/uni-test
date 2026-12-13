import json
import os
import shutil
import tempfile
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

import pandas as pd

ML_DIR = Path(__file__).resolve().parents[1]
ROOT = ML_DIR.parent
ARTIFACTS_DIR = ML_DIR / "artifacts"
PLOTS = (
    "sales_overview.png",
    "data_overview.png",
    "learning_curve.png",
    "forecast_vs_actual.png",
    "model_comparison.png",
    "before_after.png",
)
MODEL_FILES = ("history.csv", "metrics.json", "params.json", "errors_product.csv")
PUBLISHED: tuple[tuple[str, Path], ...] = (
    *((f"plots/{name}", ARTIFACTS_DIR / "plots" / name) for name in PLOTS),
    *(
        (f"{model}/{name}", ARTIFACTS_DIR / model / name)
        for model in ("model1", "model2")
        for name in MODEL_FILES
    ),
    ("model1.pt", ROOT / "model1.pt"),
    ("model2.pt", ROOT / "model2.pt"),
    ("runs.csv", ARTIFACTS_DIR / "runs.csv"),
    ("backtest.csv", ARTIFACTS_DIR / "backtest.csv"),
    ("forecast.csv", ARTIFACTS_DIR / "forecast.csv"),
    ("metrics.json", ARTIFACTS_DIR / "metrics.json"),
)


OPTIONAL: tuple[tuple[str, Path], ...] = (
    *(
        (f"{model}/{name}", ARTIFACTS_DIR / model / name)
        for model in ("model3", "model4")
        for name in MODEL_FILES
    ),
    ("model3.pt", ROOT / "model3.pt"),
    ("model4.pt", ROOT / "model4.pt"),
    ("improvement2.json", ARTIFACTS_DIR / "improvement2.json"),
    ("improvement3.json", ARTIFACTS_DIR / "improvement3.json"),
)


@contextmanager
def staging() -> Iterator[Path]:
    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    folder = Path(tempfile.mkdtemp(prefix=".staging-", dir=ARTIFACTS_DIR))
    for sub in ("plots", "model1", "model2", "model3", "model4"):
        (folder / sub).mkdir()
    try:
        yield folder
    finally:
        shutil.rmtree(folder)


def publish(folder: Path) -> None:
    missing = [name for name, _ in PUBLISHED if not (folder / name).exists()]
    if missing:
        raise FileNotFoundError(
            f"Обучение не создало файлы {', '.join(missing)}; прежние файлы оставлены. "
            "Запустите обучение снова."
        )
    present = [(name, target) for name, target in OPTIONAL if (folder / name).exists()]
    stale = [target for name, target in OPTIONAL if not (folder / name).exists()]
    for name, target in (*present, *PUBLISHED):
        target.parent.mkdir(parents=True, exist_ok=True)
        os.replace(folder / name, target)
    for target in stale:
        target.unlink(missing_ok=True)


def write_json(path: Path, payload: dict[str, object]) -> None:
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_csv(path: Path, frame: pd.DataFrame) -> None:
    frame.to_csv(path, index=False, lineterminator="\n")

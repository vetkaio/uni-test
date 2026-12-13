import json
import sys
from pathlib import Path

from ml.evaluation.backtest import run_backtest
from ml.evaluation.metrics import scores, weekly_wape
from ml.features.features import calendar_features
from ml.features.loading import load_sales
from ml.features.split import block_starts, split_days
from ml.model.checkpoint import load_checkpoint
from ml.model.network import predict

ROOT = Path(__file__).resolve().parents[2]
ARTIFACTS_DIR = Path(__file__).resolve().parents[1] / "artifacts"


def main() -> None:
    data = load_sales()
    split = split_days(len(data.days))
    starts = block_starts(split.test)
    calendar = calendar_features(data.days, data.closed)
    same = True
    print(f"{'Модель':<8} {'MAE':>8} {'RMSE':>8} {'WAPE, %':>8}  Совпадает с сохранённым")
    listed = json.loads((ARTIFACTS_DIR / "metrics.json").read_text(encoding="utf-8"))["models"]
    for entry in listed:
        name = Path(entry["file"]).stem
        trained, _ = load_checkpoint(ROOT / entry["file"])
        backtest = run_backtest(
            data.qty,
            starts,
            lambda blocks, model=trained: predict(model, data.qty, calendar, blocks),
        )
        actual, forecast = backtest.actual, backtest.forecasts["gru"]
        fresh = {**scores(actual, forecast), "weekly_wape": round(weekly_wape(actual, forecast), 4)}
        saved_path = ARTIFACTS_DIR / name / "metrics.json"
        saved = json.loads(saved_path.read_text(encoding="utf-8"))["test"]
        match = all(fresh[key] == saved[key] for key in ("mae", "rmse", "wape", "weekly_wape"))
        same = same and match
        print(
            f"{name:<8} {fresh['mae']:>8.3f} {fresh['rmse']:>8.3f} {100 * fresh['wape']:>8.2f}  "
            f"{'да' if match else 'НЕТ'}"
        )
    if not same:
        print("Метрики из файлов моделей не совпали с сохранёнными. Обучите модели заново.")
        sys.exit(1)


if __name__ == "__main__":
    main()

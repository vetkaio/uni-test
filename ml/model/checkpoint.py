from pathlib import Path

import torch

from ml.features.features import Scaler
from ml.model.network import DemandGru, ModelSpec, Trained


def save_checkpoint(
    path: Path, trained: Trained, epochs: tuple[int, ...], codes: list[str], trained_until: str
) -> None:
    model = trained.models[0]
    torch.save(
        {
            "state_dicts": [member.state_dict() for member in trained.models],
            "spec": trained.spec.as_dict(),
            "epochs": list(epochs),
            "n_items": model.n_items,
            "n_calendar": model.n_calendar,
            "horizon": model.horizon,
            "codes": codes,
            "scaler_mean": torch.from_numpy(trained.scaler.mean),
            "scaler_std": torch.from_numpy(trained.scaler.std),
            "scaler_log": trained.scaler.log,
            "trained_until": trained_until,
        },
        path,
    )


def load_checkpoint(path: Path) -> tuple[Trained, dict[str, object]]:
    if not path.exists():
        raise FileNotFoundError(
            f"Нет файла модели {path}. Обучите модели: .venv/bin/python -m ml.training.train"
        )
    saved = torch.load(path, weights_only=True)
    spec = ModelSpec(**saved["spec"])
    models = []
    for state in saved["state_dicts"]:
        model = DemandGru(spec, saved["n_items"], saved["n_calendar"], saved["horizon"])
        model.load_state_dict(state)
        models.append(model)
    scaler = Scaler(
        mean=saved["scaler_mean"].numpy(), std=saved["scaler_std"].numpy(), log=saved["scaler_log"]
    )
    return Trained(models=tuple(models), scaler=scaler, spec=spec), saved

import copy
import math
import random
from dataclasses import dataclass

import numpy as np
import torch
from torch import nn

from ml.features.features import Windows, fit_scaler, history, make_windows, target_starts
from ml.model.network import DemandGru, ModelSpec, Trained, as_tensors

MAX_EPOCHS = 100
BATCH_SIZE = 32
SEED = 2024


def set_seeds(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)


@dataclass(frozen=True)
class FitResult:
    model: DemandGru
    epochs: int
    train_loss: list[float]
    val_loss: list[float]


LOSSES = {"mse": nn.functional.mse_loss, "l1": nn.functional.l1_loss}


def _held_out_loss(spec: ModelSpec, model: DemandGru, windows: Windows) -> float:
    model.eval()
    with torch.no_grad():
        output = model(*as_tensors(windows.inputs))
        return float(LOSSES[spec.loss](output, torch.from_numpy(windows.target)))


def fit_model(
    spec: ModelSpec,
    train: Windows,
    validation: Windows | None,
    epochs: int,
    n_items: int,
    n_calendar: int,
    seed: int = SEED,
) -> FitResult:
    set_seeds(seed)
    model = DemandGru(spec, n_items, n_calendar)
    optimizer = torch.optim.Adam(
        model.parameters(), lr=spec.learning_rate, weight_decay=spec.weight_decay
    )
    generator = torch.Generator().manual_seed(seed)
    tensors = as_tensors(train.inputs)
    target = torch.from_numpy(train.target)
    train_loss: list[float] = []
    val_loss: list[float] = []
    best_state = copy.deepcopy(model.state_dict())
    best_epoch = 0
    for epoch in range(1, epochs + 1):
        model.train()
        total = 0.0
        for batch in torch.randperm(len(target), generator=generator).split(BATCH_SIZE):
            optimizer.zero_grad()
            output = model(*(values[batch] for values in tensors))
            loss = LOSSES[spec.loss](output, target[batch])
            loss.backward()
            optimizer.step()
            total += loss.item() * len(batch)
        train_loss.append(total / len(target))
        if validation is None:
            continue
        val_loss.append(_held_out_loss(spec, model, validation))
        if val_loss[-1] < min(val_loss[:-1], default=math.inf):
            best_state = copy.deepcopy(model.state_dict())
            best_epoch = epoch
        elif epoch - best_epoch >= spec.patience:
            break
    if validation is None:
        return FitResult(model, epochs, train_loss, val_loss)
    model.load_state_dict(best_state)
    return FitResult(model, best_epoch, train_loss, val_loss)


def member_seed(member: int) -> int:
    return SEED + member


def train_on(
    spec: ModelSpec, epochs: tuple[int, ...], qty: np.ndarray, calendar: np.ndarray, end: int
) -> Trained:
    scaler = fit_scaler(qty, end, spec.log_target)
    starts = target_starts(0, end - 1, history(spec.window, spec.lags))
    windows = make_windows(scaler.transform(qty[:end]), calendar, starts, spec.window, spec.lags)
    width = calendar.shape[1]
    models = tuple(
        fit_model(spec, windows, None, count, qty.shape[1], width, member_seed(member)).model
        for member, count in enumerate(epochs)
    )
    return Trained(models=models, scaler=scaler, spec=spec)

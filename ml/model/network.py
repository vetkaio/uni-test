from dataclasses import asdict, dataclass

import numpy as np
import torch
from torch import nn

from ml.features.features import HORIZON, LAG_FEATURES, Inputs, Scaler, make_inputs


@dataclass(frozen=True)
class ModelSpec:
    window: int
    layers: int
    hidden: int
    learning_rate: float
    calendar: bool
    log_target: bool
    loss: str = "mse"
    members: int = 1
    per_series: bool = False
    lags: bool = False
    embedding: int = 8
    dropout: float = 0.0
    weight_decay: float = 0.0
    patience: int = 10

    def as_dict(self) -> dict[str, int | float | bool]:
        return asdict(self)


class DemandGru(nn.Module):
    def __init__(
        self, spec: ModelSpec, n_items: int, n_calendar: int, horizon: int = HORIZON
    ) -> None:
        super().__init__()
        self.spec = spec
        self.n_items = n_items
        self.n_calendar = n_calendar
        self.horizon = horizon
        calendar = n_calendar if spec.calendar else 0
        series = 1 if spec.per_series else n_items
        lag_width = LAG_FEATURES * series if spec.lags else 0
        embedding = spec.embedding if spec.per_series else 0
        self.gru = nn.GRU(series + calendar, spec.hidden, num_layers=spec.layers, batch_first=True)
        self.head = nn.Sequential(
            nn.Linear(spec.hidden + horizon * (calendar + lag_width) + embedding, 2 * spec.hidden),
            nn.ReLU(),
            nn.Linear(2 * spec.hidden, horizon * series),
        )
        if spec.per_series:
            self.items = nn.Embedding(n_items, spec.embedding)

    def _drop(self, values: torch.Tensor) -> torch.Tensor:
        if self.spec.dropout == 0:
            return values
        return nn.functional.dropout(values, self.spec.dropout, self.training)

    def forward(
        self,
        sales: torch.Tensor,
        calendar_past: torch.Tensor,
        calendar_future: torch.Tensor,
        lags: torch.Tensor,
    ) -> torch.Tensor:
        count, window, n_items = sales.shape
        if self.spec.per_series:
            sequence = [sales.permute(0, 2, 1).reshape(count * n_items, window, 1)]
            past_days = calendar_past.unsqueeze(1).expand(-1, n_items, -1, -1)
            future_days = calendar_future.reshape(count, 1, -1).expand(-1, n_items, -1)
            calendar_seq = past_days.reshape(count * n_items, window, -1)
            future = [future_days.reshape(count * n_items, -1)]
            lag_values = lags.permute(0, 2, 1, 3).reshape(count * n_items, -1)
            items = torch.arange(n_items).repeat(count)
            extra = [self.items(items)]
        else:
            sequence = [sales]
            calendar_seq = calendar_past
            future = [calendar_future.reshape(count, -1)]
            lag_values = lags.reshape(count, -1)
            extra = []
        if self.spec.calendar:
            sequence.append(calendar_seq)
        else:
            future = []
        _, state = self.gru(self._drop(torch.cat(sequence, dim=2)))
        joined = torch.cat([self._drop(state[-1]), *future, lag_values, *extra], dim=1)
        output = self.head(joined)
        if self.spec.per_series:
            return output.view(count, n_items, self.horizon).permute(0, 2, 1)
        return output.view(count, self.horizon, n_items)


def as_tensors(inputs: Inputs) -> tuple[torch.Tensor, ...]:
    return tuple(
        torch.from_numpy(values)
        for values in (inputs.sales, inputs.calendar_past, inputs.calendar_future, inputs.lags)
    )


@dataclass(frozen=True)
class Trained:
    models: tuple[DemandGru, ...]
    scaler: Scaler
    spec: ModelSpec


def predict(
    trained: Trained, qty: np.ndarray, calendar: np.ndarray, starts: list[int]
) -> np.ndarray:
    scaled = trained.scaler.transform(qty)
    spec = trained.spec
    tensors = as_tensors(make_inputs(scaled, calendar, starts, spec.window, spec.lags))
    forecasts = []
    for model in trained.models:
        model.eval()
        with torch.no_grad():
            output = model(*tensors).numpy()
        forecasts.append(trained.scaler.inverse(output.astype(np.float64)))
    return np.round(np.clip(np.mean(forecasts, axis=0), 0.0, None), 2)

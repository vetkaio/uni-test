from dataclasses import dataclass

from ml.features.features import HORIZON

VALIDATION_DAYS = 56
TEST_DAYS = 56


@dataclass(frozen=True)
class Split:
    train: range
    validation: range
    test: range


def split_days(
    n_days: int, validation_days: int = VALIDATION_DAYS, test_days: int = TEST_DAYS
) -> Split:
    train_end = n_days - validation_days - test_days
    if train_end <= 0:
        raise ValueError(f"Слишком мало дней для разбиения: {n_days}.")
    validation_end = n_days - test_days
    return Split(
        train=range(0, train_end),
        validation=range(train_end, validation_end),
        test=range(validation_end, n_days),
    )


def block_starts(part: range, horizon: int = HORIZON) -> list[int]:
    if len(part) % horizon:
        raise ValueError(f"Период из {len(part)} дней не делится на блоки по {horizon} дней.")
    return list(range(part.start, part.stop, horizon))

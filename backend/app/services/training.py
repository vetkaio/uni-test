import importlib.util
import os
import subprocess
import sys
import threading

from flask import current_app

from backend.app.clock import iso, utc_now
from backend.app.enums import RunStatus
from backend.app.errors import AppError
from backend.app.models import TrainingRun, User
from backend.app.repos import training_runs

PROCESSES: dict[int, subprocess.Popen[bytes]] = {}
LOCK = threading.Lock()
INTERRUPTED = "Обучение прервалось: процесс сервера перезапускался. Запустите обучение снова."


def _alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def _outcome(run: TrainingRun) -> tuple[RunStatus, str | None] | None:
    process = PROCESSES.get(run.id)
    if process is None:
        return None if _alive(run.pid) else (RunStatus.FAILED, INTERRUPTED)
    code = process.poll()
    if code is None:
        return None
    PROCESSES.pop(run.id)
    if code == 0:
        return RunStatus.DONE, None
    return (
        RunStatus.FAILED,
        f"Обучение завершилось с ошибкой (код {code}). Подробности — в журнале сервера; "
        "исправьте причину и запустите обучение снова.",
    )


def _settle() -> list[TrainingRun]:
    still_running = []
    for run in training_runs.running():
        outcome = _outcome(run)
        if outcome is None:
            still_running.append(run)
        else:
            training_runs.settle(run, outcome[0], utc_now(), outcome[1])
    return still_running


def start(starter: User) -> None:
    if importlib.util.find_spec("torch") is None:
        raise AppError(
            "torch_missing",
            "На сервере не установлен PyTorch, обучение здесь недоступно. "
            "Обучите модель на компьютере с PyTorch и перенесите папку ml/artifacts.",
            503,
        )
    with LOCK:
        if _settle():
            raise AppError(
                "training_running",
                "Обучение уже идёт. Дождитесь его окончания и обновите страницу.",
                409,
            )
        process = subprocess.Popen(
            [sys.executable, "-m", "ml.training.train"], cwd=current_app.config["PROJECT_ROOT"]
        )
        try:
            run = training_runs.add(process.pid, starter.id)
        except Exception:
            process.terminate()
            raise
        PROCESSES[run.id] = process


def status() -> dict[str, object]:
    _settle()
    run = training_runs.latest()
    if run is None:
        return {"running": False, "finished_at": None, "failed": None}
    return {
        "running": run.status == RunStatus.RUNNING,
        "finished_at": iso(run.finished_at) if run.finished_at is not None else None,
        "failed": run.message if run.status == RunStatus.FAILED else None,
    }


def runs() -> list[TrainingRun]:
    _settle()
    return training_runs.newest_first()

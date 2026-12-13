import os
import runpy
import secrets
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
DATABASE_FILE = DATA_DIR / "pos.db"
SECRET_FILE = DATA_DIR / "secret.key"
PORT = 5050
ML_COMMANDS = {
    "data": ("ml.dataset.download", "ml.dataset.prepare"),
    "train": ("ml.training.train",),
    "evaluate": ("ml.evaluation.evaluate",),
    "predict": ("ml.evaluation.predict",),
}


def secret_key() -> str:
    if not SECRET_FILE.is_file():
        SECRET_FILE.write_text(secrets.token_hex(32), encoding="utf-8")
    return SECRET_FILE.read_text(encoding="utf-8").strip()


def prepare_environment() -> None:
    os.chdir(ROOT)
    DATA_DIR.mkdir(exist_ok=True)
    os.environ.setdefault("DATABASE_URL", f"sqlite:///{DATABASE_FILE}")
    os.environ.setdefault("SECRET_KEY", secret_key())


def create_web_app():
    from backend.app import create_app

    return create_app({"SESSION_COOKIE_SECURE": False})


def ensure_dataset() -> None:
    if not (ROOT / "ml" / "data" / "sales.csv").is_file():
        print("Набор данных не найден: скачиваю его по ссылке и готовлю к работе.")
        run_ml(ML_COMMANDS["data"], [])


def fill_database(app) -> None:
    from backend.app import db
    from backend.app.errors import AppError
    from backend.app.services import seed

    ensure_dataset()
    with app.app_context():
        db.create_tables()
        try:
            counts = seed.run()
        except AppError as error:
            raise SystemExit(f"База не заполнена: {error.message}") from error
        db.commit()
    for label, value in counts.items():
        print(f"{label}: {value}")


def run_web() -> None:
    database_existed = DATABASE_FILE.is_file()
    app = create_web_app()
    if not database_existed and os.environ["DATABASE_URL"].endswith(str(DATABASE_FILE)):
        fill_database(app)
    if not (ROOT / "frontend" / "dist" / "index.html").is_file():
        print("Интерфейс не собран: выполните в папке frontend команды pnpm install и pnpm build.")
    print(f"Откройте http://localhost:{PORT}")
    app.run(host="127.0.0.1", port=PORT)


def run_ml(modules: tuple[str, ...], arguments: list[str]) -> None:
    sys.argv = [sys.argv[0], *arguments]
    for module in modules:
        runpy.run_module(module, run_name="__main__")


def main() -> None:
    prepare_environment()
    command = sys.argv[1] if len(sys.argv) > 1 else "web"
    if command == "web":
        run_web()
    elif command == "seed":
        fill_database(create_web_app())
    elif command in ML_COMMANDS:
        run_ml(ML_COMMANDS[command], sys.argv[2:])
    else:
        raise SystemExit(
            f"Неизвестная команда «{command}». Команды: web, data, train, evaluate, predict, seed."
        )


if __name__ == "__main__":
    main()

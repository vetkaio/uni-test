from pathlib import Path

import click
from flask import Flask, current_app

from backend.app import db
from backend.app.errors import AppError
from backend.app.services import seed


@click.command("init-db")
def init_db() -> None:
    db.create_tables()
    click.echo("Таблицы созданы.")


@click.command("seed")
def seed_db() -> None:
    try:
        counts = seed.run()
    except AppError as error:
        raise click.ClickException(error.message) from error
    db.commit()
    for label, value in counts.items():
        click.echo(f"{label}: {value}")


@click.command("dump-schema")
def dump_schema() -> None:
    target = Path(current_app.config["SCHEMA_FILE"])
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(db.schema_sql(), encoding="utf-8")
    click.echo(f"Схема записана в {target}.")


def init_app(app: Flask) -> None:
    for command in (init_db, seed_db, dump_schema):
        app.cli.add_command(command)

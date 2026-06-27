import os

import click
from dotenv import load_dotenv
from flask import Flask

from .bible_loader import import_bible_from_files
from .db import db
from .routes import main_bp


def create_app():
    load_dotenv()

    app = Flask(__name__)

    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "dev-secret-key")
    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv(
        "DATABASE_URL",
        "postgresql+psycopg://postgres:postgres@localhost:5432/open_source_bible_dev",
    )
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)
    app.register_blueprint(main_bp)

    @app.cli.command("init-db")
    def init_db_command():
        from .models import Book, Chapter, Verse  # noqa: F401

        db.create_all()
        click.echo("Database tables created.")

    @app.cli.command("reset-db")
    def reset_db_command():
        from .models import Book, Chapter, Verse  # noqa: F401

        db.drop_all()
        db.create_all()
        click.echo("Database reset complete.")

    @app.cli.command("import-bible")
    @click.option("--root", default=None, help="Bible root folder. Defaults to BIBLE_ROOT or bible.")
    @click.option("--reset/--no-reset", default=False, help="Delete existing Bible rows before importing.")
    def import_bible_command(root, reset):
        root = root or os.getenv("BIBLE_ROOT", "bible")
        summary = import_bible_from_files(root=root, reset=reset)

        click.echo(
            f"Imported {summary['books']} books, "
            f"{summary['chapters']} chapters, "
            f"{summary['verses']} verses."
        )

    return app

import os
from pathlib import Path

import click
from flask import Flask

from .extensions import db


def create_app(config_prueba=None):
    app = Flask(__name__)

    app.config.from_mapping(
        SQLALCHEMY_DATABASE_URI="sqlite:///aularh.sqlite3",
        SECRET_KEY=os.getenv("AULARH_SECRET_KEY"),
    )

    if config_prueba:
        app.config.update(config_prueba)
    Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    db.init_app(app)

    from . import models
    from .principal import principal_bp
    from .empleados import empleados_bp
    from .cursos import cursos_bp
    app.register_blueprint(cursos_bp)
    from .inscripciones import inscripciones_bp
    app.register_blueprint(inscripciones_bp)
    from .auth import configurar_auth
    configurar_auth(app)
    app.register_blueprint(principal_bp)
    app.register_blueprint(empleados_bp)

    @app.cli.command("init-db")
    def init_db():
        """Crea las tablas de AulaRH que todavía no existen."""
        db.create_all()
        click.echo("Base de AulaRH inicializada.")

    return app

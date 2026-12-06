import click
from flask import (
    Blueprint, abort, redirect, render_template, request, session, url_for,
)
from flask_login import (
    LoginManager, current_user, login_required, login_user, logout_user,
)
from flask_wtf import FlaskForm
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from werkzeug.security import check_password_hash, generate_password_hash
from wtforms import PasswordField, StringField
from wtforms.validators import DataRequired, Length

from .extensions import db
from .models import Usuario


auth_bp = Blueprint("auth", __name__, url_prefix="/auth")
login_manager = LoginManager()
login_manager.login_view = "auth.ingresar"
login_manager.login_message = None


class LoginForm(FlaskForm):
    usuario = StringField(
        "Usuario",
        validators=[
            DataRequired(message="Ingresá tu usuario."),
            Length(max=80, message="El usuario admite hasta 80 caracteres."),
        ],
    )
    clave = PasswordField(
        "Contraseña",
        validators=[DataRequired(message="Ingresá tu contraseña.")],
    )


@login_manager.user_loader
def cargar_usuario(usuario_id):
    try:
        return db.session.get(Usuario, int(usuario_id))
    except (TypeError, ValueError):
        return None


@auth_bp.route("/ingresar", methods=["GET", "POST"])
def ingresar():
    if current_user.is_authenticated:
        return redirect(url_for("principal.inicio"))

    form = LoginForm()
    error = None

    if form.validate_on_submit():
        nombre = form.usuario.data.strip().lower()
        usuario = db.session.scalar(
            select(Usuario).where(Usuario.nombre_usuario == nombre)
        )

        if usuario is not None and check_password_hash(
            usuario.password_hash, form.clave.data
        ):
            session.clear()
            login_user(usuario)
            return redirect(url_for("principal.inicio"))

        error = "Usuario o contraseña incorrectos."

    return render_template("auth/ingresar.html", form=form, error=error)


@auth_bp.post("/salir")
@login_required
def salir():
    form = FlaskForm()
    if not form.validate_on_submit():
        abort(400, description="Recargá la página y volvé a cerrar sesión.")

    logout_user()
    session.clear()
    return redirect(url_for("auth.ingresar"))


def configurar_auth(app):
    login_manager.init_app(app)
    app.register_blueprint(auth_bp)

    @app.before_request
    def exigir_sesion():
        # Si la URL no existe, conservamos el 404 normal.
        if request.endpoint in (None, "static", "auth.ingresar"):
            return None
        if not current_user.is_authenticated:
            return login_manager.unauthorized()
        return None

    @app.context_processor
    def formulario_de_salida():
        return {"form_salida": FlaskForm()} if current_user.is_authenticated else {}

    @app.cli.command("crear-usuario")
    @click.option("--usuario", prompt="Nombre de usuario")
    @click.password_option(
        "--clave",
        prompt="Contraseña",
        confirmation_prompt="Repetí la contraseña",
    )
    def crear_usuario(usuario, clave):
        """Crea una cuenta local sin mostrar la contraseña."""
        nombre = usuario.strip().lower()

        if not nombre or len(nombre) > 80:
            raise click.ClickException("El usuario debe tener entre 1 y 80 caracteres.")
        if len(clave) < 12:
            raise click.ClickException("Usá una contraseña de al menos 12 caracteres.")

        cuenta = Usuario(
            nombre_usuario=nombre,
            password_hash=generate_password_hash(clave),
        )
        db.session.add(cuenta)

        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise click.ClickException("No se creó la cuenta: el usuario ya existe.")

        click.echo(f"Usuario '{nombre}' creado.")
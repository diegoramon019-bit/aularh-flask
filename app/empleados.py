from flask import Blueprint, current_app, redirect, render_template, url_for
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from .extensions import db
from .formularios import EmpleadoForm
from .models import Empleado
from flask_wtf import FlaskForm


empleados_bp = Blueprint("empleados", __name__, url_prefix="/empleados")


@empleados_bp.get("/")
def listar():
    consulta = select(Empleado).order_by(Empleado.apellido, Empleado.nombre)
    empleados = db.session.scalars(consulta).all()
    return render_template("empleados/lista.html", empleados=empleados)
@empleados_bp.route("/<int:empleado_id>/eliminar", methods=["GET", "POST"])
def eliminar(empleado_id):
    empleado = db.get_or_404(Empleado, empleado_id)
    form = FlaskForm()
    error = None
    bloqueado = bool(empleado.inscripciones)

    if form.validate_on_submit() and not bloqueado:
        try:
            db.session.delete(empleado)
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            # La base también protege la ficha si alguien registra
            # una inscripción después de abrir la confirmación.
            bloqueado = bool(empleado.inscripciones)
            if not bloqueado:
                error = "No se pudo eliminar el empleado. La ficha se conservó."
        else:
            return redirect(url_for("empleados.listar"))

    return render_template(
        "empleados/eliminar.html",
        empleado=empleado,
        form=form,
        bloqueado=bloqueado,
        error=error,
    )

@empleados_bp.route("/<int:empleado_id>/editar", methods=["GET", "POST"])
def editar(empleado_id):
    empleado = db.get_or_404(Empleado, empleado_id)
    form = EmpleadoForm(obj=empleado)
    error = None

    if form.validate_on_submit():
        empleado.documento = form.documento.data
        empleado.nombre = form.nombre.data
        empleado.apellido = form.apellido.data
        empleado.email = form.email.data.lower()

        try:
            db.session.commit()
        except IntegrityError as exc:
            db.session.rollback()
            detalle = str(exc.orig)

            if "UNIQUE constraint failed: empleado.documento" in detalle:
                form.documento.errors.append(
                    "Este documento pertenece a otro empleado."
                )
            elif "UNIQUE constraint failed: empleado.email" in detalle:
                form.email.errors.append(
                    "Este correo pertenece a otro empleado."
                )
            else:
                error = "No se pudieron guardar los cambios."
        else:
            return redirect(url_for("empleados.listar"))

    return render_template(
        "empleados/formulario.html",
        form=form,
        error=error,
        editando=True,
    )
@empleados_bp.route("/nuevo", methods=["GET", "POST"])
def crear():
    form = EmpleadoForm()
    error = None

    if form.validate_on_submit():
        empleado = Empleado(
            documento=form.documento.data,
            nombre=form.nombre.data,
            apellido=form.apellido.data,
            email=form.email.data.lower(),
        )
        db.session.add(empleado)

        try:
            db.session.commit()
        except IntegrityError as exc:
            db.session.rollback()
            detalle = str(exc.orig)

            if "UNIQUE constraint failed: empleado.documento" in detalle:
                form.documento.errors.append("Este documento ya está registrado.")
            elif "UNIQUE constraint failed: empleado.email" in detalle:
                form.email.errors.append("Este correo ya está registrado.")
            else:
                current_app.logger.warning("Error de integridad al crear empleado: %s", detalle)
                error = "No se pudo guardar el empleado."
        else:
            return redirect(url_for("empleados.listar"))


        

    return render_template("empleados/formulario.html", form=form, error=error)

    
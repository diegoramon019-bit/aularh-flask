from flask import Blueprint, current_app, redirect, render_template, url_for
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from .extensions import db
from .formularios import EmpleadoForm
from .models import Empleado


empleados_bp = Blueprint("empleados", __name__, url_prefix="/empleados")


@empleados_bp.get("/")
def listar():
    consulta = select(Empleado).order_by(Empleado.apellido, Empleado.nombre)
    empleados = db.session.scalars(consulta).all()
    return render_template("empleados/lista.html", empleados=empleados)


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
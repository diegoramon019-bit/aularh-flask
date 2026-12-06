from flask import Blueprint, abort, redirect, render_template, request, url_for
from flask_wtf import FlaskForm
from sqlalchemy import select
from sqlalchemy.orm import joinedload

from .extensions import db
from .formularios import InscripcionForm
from .models import Curso, Empleado, Inscripcion
from .servicio_inscripciones import ErrorInscripcion, inscribir


inscripciones_bp = Blueprint(
    "inscripciones", __name__, url_prefix="/inscripciones"
)


@inscripciones_bp.get("/")
def listar():
    consulta = (
        select(Inscripcion)
        .options(
            joinedload(Inscripcion.empleado),
            joinedload(Inscripcion.curso),
        )
        .order_by(Inscripcion.fecha_inscripcion.desc(), Inscripcion.id.desc())
    )

    filtro = request.args.get("curso", type=int)
    if filtro is not None:
        consulta = consulta.where(Inscripcion.curso_id == filtro)
    cursos = db.session.scalars(select(Curso).order_by(Curso.titulo)).all()
    return render_template(
        "inscripciones/lista.html", cursos=cursos, filtro=filtro,
        inscripciones=db.session.scalars(consulta).all(),
        form_cancelar=FlaskForm(),
    )


@inscripciones_bp.route("/nueva", methods=["GET", "POST"])
def crear():
    form = InscripcionForm()
    error = None

    empleados = db.session.scalars(
        select(Empleado).order_by(Empleado.apellido, Empleado.nombre)
    ).all()
    cursos = db.session.scalars(
        select(Curso).order_by(Curso.fecha, Curso.titulo)
    ).all()

    form.empleado_id.choices = [
        (e.id, f"{e.apellido}, {e.nombre} · {e.documento}")
        for e in empleados
    ]
    form.curso_id.choices = [
        (c.id, f"{c.titulo} · {c.fecha:%d/%m/%Y}")
        for c in cursos
    ]

    if form.validate_on_submit():
        try:
            inscribir(form.empleado_id.data, form.curso_id.data)
        except ErrorInscripcion as exc:
            error = str(exc)
        else:
            return redirect(url_for("inscripciones.listar"))

    return render_template(
        "inscripciones/formulario.html",
        form=form,
        error=error,
        hay_opciones=bool(empleados and cursos),
    )


@inscripciones_bp.post("/<int:inscripcion_id>/cancelar")
def cancelar(inscripcion_id):
    form = FlaskForm()
    if not form.validate_on_submit():
        abort(400, description="Confirmación no válida. Recargá el listado.")

    inscripcion = db.get_or_404(Inscripcion, inscripcion_id)
    db.session.delete(inscripcion)
    db.session.commit()
    return redirect(url_for("inscripciones.listar"))

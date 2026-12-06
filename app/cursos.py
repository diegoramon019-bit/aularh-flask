from flask import Blueprint, redirect, render_template, request, url_for
from flask_wtf import FlaskForm
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError

from .extensions import db
from .formularios import CursoForm
from .models import Curso, Inscripcion


cursos_bp = Blueprint("cursos", __name__, url_prefix="/cursos")


def cantidad_inscriptos(curso_id):
    consulta = select(func.count(Inscripcion.id)).where(
        Inscripcion.curso_id == curso_id
    )
    return db.session.scalar(consulta)


@cursos_bp.get("/")
def listar():
    busqueda = request.args.get("q", "").strip()

    consulta = (
        select(Curso, func.count(Inscripcion.id).label("inscriptos"))
        .outerjoin(Inscripcion, Inscripcion.curso_id == Curso.id)
        .group_by(Curso.id)
        .order_by(Curso.fecha, Curso.titulo)
    )

    if busqueda:
        consulta = consulta.where(
            Curso.titulo.icontains(busqueda, autoescape=True)
        )

    filas = db.session.execute(consulta).all()
    return render_template("cursos/lista.html", filas=filas, busqueda=busqueda)


@cursos_bp.route("/nuevo", methods=["GET", "POST"])
def crear():
    form = CursoForm()
    error = None

    if form.validate_on_submit():
        curso = Curso(
            titulo=form.titulo.data,
            fecha=form.fecha.data,
            cupo=form.cupo.data,
        )
        db.session.add(curso)

        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            error = "No se pudo guardar el curso. Revisá los datos."
        else:
            return redirect(url_for("cursos.listar"))

    return render_template(
        "cursos/formulario.html", form=form, editando=False, error=error
    )


@cursos_bp.route("/<int:curso_id>/editar", methods=["GET", "POST"])
def editar(curso_id):
    curso = db.get_or_404(Curso, curso_id)
    form = CursoForm(obj=curso)
    error = None

    if form.validate_on_submit():
        inscriptos = cantidad_inscriptos(curso.id)

        if form.cupo.data < inscriptos:
            form.cupo.errors.append(
                f"Ya hay {inscriptos} inscriptos. El cupo no puede ser menor."
            )
        else:
            curso.titulo = form.titulo.data
            curso.fecha = form.fecha.data
            curso.cupo = form.cupo.data

            try:
                db.session.commit()
            except IntegrityError:
                db.session.rollback()
                error = "No se pudieron guardar los cambios."
            else:
                return redirect(url_for("cursos.listar"))

    return render_template(
        "cursos/formulario.html", form=form, editando=True, error=error
    )


@cursos_bp.route("/<int:curso_id>/eliminar", methods=["GET", "POST"])
def eliminar(curso_id):
    curso = db.get_or_404(Curso, curso_id)
    form = FlaskForm()
    inscriptos = cantidad_inscriptos(curso.id)
    error = None

    if form.validate_on_submit() and inscriptos == 0:
        try:
            db.session.delete(curso)
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            inscriptos = cantidad_inscriptos(curso.id)
            error = "No se pudo eliminar el curso. El registro se conservó."
        else:
            return redirect(url_for("cursos.listar"))

    return render_template(
        "cursos/eliminar.html",
        curso=curso,
        form=form,
        inscriptos=inscriptos,
        error=error,
    )
from datetime import date

from flask import Blueprint, render_template
from sqlalchemy import func, select

from .extensions import db
from .models import Curso, Empleado, Inscripcion

principal_bp = Blueprint("principal", __name__)


@principal_bp.get("/")
def inicio():
    totales = [
        db.session.scalar(select(func.count()).select_from(modelo))
        for modelo in (Empleado, Curso, Inscripcion)
    ]
    agenda = db.session.execute(
        select(Curso, func.count(Inscripcion.id))
        .outerjoin(Inscripcion, Inscripcion.curso_id == Curso.id)
        .where(Curso.fecha >= date.today())
        .group_by(Curso.id).order_by(Curso.fecha, Curso.titulo).limit(5)
    ).all()
    return render_template("inicio.html", totales=totales, agenda=agenda)

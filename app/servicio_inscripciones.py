from datetime import date

from sqlalchemy import func, insert, literal, select
from sqlalchemy.exc import IntegrityError

from .extensions import db
from .models import Curso, Inscripcion


class ErrorInscripcion(ValueError):
    """La inscripción no cumple una regla del sistema."""


def inscribir(empleado_id, curso_id):
    ocupados = (
        select(func.count(Inscripcion.id))
        .where(Inscripcion.curso_id == curso_id)
        .scalar_subquery()
    )

    # Solo genera una fila para insertar si el curso existe y tiene lugar.
    candidato = (
        select(literal(empleado_id), Curso.id, literal(date.today()))
        .where(Curso.id == curso_id, ocupados < Curso.cupo)
    )

    sentencia = insert(Inscripcion.__table__).from_select(
        ["empleado_id", "curso_id", "fecha_inscripcion"],
        candidato,
    )

    try:
        db.session.execute(sentencia)

        # En SQLite, changes() indica cuántas filas insertó esa sentencia.
        if db.session.scalar(select(func.changes())) == 0:
            db.session.rollback()
            raise ErrorInscripcion(
                "No se pudo inscribir: el curso ya no existe o no tiene cupos disponibles."
            )

        db.session.commit()

    except IntegrityError as exc:
        db.session.rollback()
        if "UNIQUE constraint failed" in str(exc.orig):
            raise ErrorInscripcion(
                "Este empleado ya está inscripto en ese curso."
            ) from exc

        raise ErrorInscripcion(
            "No se pudo registrar la inscripción. Revisá el empleado y el curso."
        ) from exc
from datetime import date

from sqlalchemy import CheckConstraint, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from flask_login import UserMixin
from .extensions import db


class Empleado(db.Model):
    __tablename__ = "empleado"

    id: Mapped[int] = mapped_column(primary_key=True)
    documento: Mapped[str] = mapped_column(String(20), unique=True)
    nombre: Mapped[str] = mapped_column(String(100))
    apellido: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(150), unique=True)

    inscripciones: Mapped[list["Inscripcion"]] = relationship(
        back_populates="empleado",
        passive_deletes="all",
    )


class Curso(db.Model):
    __tablename__ = "curso"
    __table_args__ = (
        CheckConstraint("cupo > 0", name="ck_curso_cupo_positivo"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    titulo: Mapped[str] = mapped_column(String(150))
    fecha: Mapped[date] = mapped_column()
    cupo: Mapped[int] = mapped_column()

    inscripciones: Mapped[list["Inscripcion"]] = relationship(
        back_populates="curso",
        passive_deletes="all",
    )


class Inscripcion(db.Model):
    __tablename__ = "inscripcion"
    __table_args__ = (
        UniqueConstraint(
            "empleado_id",
            "curso_id",
            name="uq_inscripcion_empleado_curso",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    empleado_id: Mapped[int] = mapped_column(
        ForeignKey("empleado.id", ondelete="RESTRICT"),
    )
    curso_id: Mapped[int] = mapped_column(
        ForeignKey("curso.id", ondelete="RESTRICT"),
    )
    fecha_inscripcion: Mapped[date] = mapped_column(default=date.today)

    empleado: Mapped["Empleado"] = relationship(back_populates="inscripciones")
    curso: Mapped["Curso"] = relationship(back_populates="inscripciones") 

class Usuario(UserMixin, db.Model):
    __tablename__ = "usuario"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre_usuario: Mapped[str] = mapped_column(String(80), unique=True)
    password_hash: Mapped[str] = mapped_column(String(255))
from flask_wtf import FlaskForm
from wtforms import DateField, EmailField, IntegerField, StringField, SubmitField
from wtforms.validators import DataRequired, Email, InputRequired, Length, NumberRange
from wtforms import DateField, EmailField, IntegerField, SelectField, StringField, SubmitField

def limpiar(valor):
    return valor.strip() if valor else valor


class EmpleadoForm(FlaskForm):
    documento = StringField(
        "Documento",
        filters=[limpiar],
        validators=[
            DataRequired(message="Ingresá el documento."),
            Length(max=20, message="Usá hasta 20 caracteres."),
        ],
    )

    nombre = StringField(
        "Nombre",
        filters=[limpiar],
        validators=[
            DataRequired(message="Ingresá el nombre."),
            Length(max=100, message="Usá hasta 100 caracteres."),
        ],
    )

    apellido = StringField(
        "Apellido",
        filters=[limpiar],
        validators=[
            DataRequired(message="Ingresá el apellido."),
            Length(max=100, message="Usá hasta 100 caracteres."),
        ],
    )

    email = EmailField(
        "Correo electrónico",
        filters=[limpiar],
        validators=[
            DataRequired(message="Ingresá el correo."),
            Email(message="Ingresá un correo válido."),
            Length(max=150, message="Usá hasta 150 caracteres."),
        ],
    )

    guardar = SubmitField("Guardar empleado")


class CursoForm(FlaskForm):
    titulo = StringField(
        "Título del curso",
        filters=[limpiar],
        validators=[
            DataRequired(message="Ingresá el título del curso."),
            Length(max=150, message="Usá hasta 150 caracteres."),
        ],
    )

    fecha = DateField(
        "Fecha del curso",
        format="%Y-%m-%d",
        validators=[
            InputRequired(message="Seleccioná la fecha del curso."),
        ],
    )

    cupo = IntegerField(
        "Cupo máximo",
        validators=[
            InputRequired(message="Ingresá el cupo máximo."),
            NumberRange(min=1, message="El cupo debe ser al menos 1."),
        ],
        render_kw={"min": 1},
    )

    guardar = SubmitField("Guardar curso")

class InscripcionForm(FlaskForm):
    empleado_id = SelectField(
        "Empleado",
        coerce=int,
        validators=[InputRequired(message="Seleccioná un empleado.")],
    )

    curso_id = SelectField(
        "Curso",
        coerce=int,
        validators=[InputRequired(message="Seleccioná un curso.")],
    )
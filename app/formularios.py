from flask_wtf import FlaskForm
from wtforms import EmailField, StringField, SubmitField
from wtforms.validators import DataRequired, Email, Length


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
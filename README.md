
# AulaRH — Gestión de capacitaciones internas

**Autor:** Diego Ramón González Sosa
**Materia:** Python Avanzado · Universidad Autónoma de Asunción

AulaRH es una aplicación web para que Recursos Humanos organice cursos internos,
registre participantes y consulte los cupos disponibles. Funciona localmente
con Flask y SQLite; no requiere un servidor de base de datos externo.

## Funcionalidades

- Iniciar y cerrar sesión. Las contraseñas se almacenan como hashes.
- Registrar, consultar, editar y eliminar empleados y cursos.
- Buscar cursos por título y consultar cupos, inscriptos y lugares disponibles.
- Inscribir empleados y cancelar inscripciones para liberar lugares.
- Impedir inscripciones duplicadas, cursos con sobrecupo y la eliminación
  de empleados o cursos que tengan inscripciones.

## Instalación local en macOS

Requisitos: Python 3.12 y una terminal ubicada en la carpeta que contiene
`requirements.txt`. Estos pasos corresponden a una instalación nueva.

1. Crear un entorno virtual e instalar las dependencias:

   ```bash
   python3.12 -m venv .venv
   source .venv/bin/activate
   python -m pip install -r requirements.txt
   python -m pip check
   ```
2. Crear la configuración privada y generar una clave para esta instalación:

   ```bash
   cp -n .env.example .env
   python -c "from dotenv import dotenv_values, set_key; from secrets import token_hex; dotenv_values('.env').get('AULARH_SECRET_KEY') or set_key('.env', 'AULARH_SECRET_KEY', token_hex(32))"
   ```

   Si `.env` ya tiene una clave, estos comandos la conservan. No subir `.env` a Git.
3. Inicializar la base y crear la primera cuenta:

   ```bash
   python -m flask --app app:create_app init-db
   python -m flask --app app:create_app crear-usuario
   ```

   Elegir un nombre de usuario y una contraseña de al menos 12 caracteres.
   La contraseña no se muestra al escribirla. La base local se crea en
   `instance/aularh.sqlite3`.
4. Iniciar el servidor de desarrollo:

   ```bash
   python -m flask --app app:create_app run --debug --port 5002
   ```

   Abrir http://127.0.0.1:5002 e ingresar con la cuenta creada.
   Para detener el servidor, presionar `Ctrl + C`. El modo de depuración es
   solo para desarrollo local.

## Modelo de datos

| Entidad      | Función                                                              |
| ------------ | --------------------------------------------------------------------- |
| Usuario      | Cuenta de acceso al sistema; no equivale a una ficha de empleado.     |
| Empleado     | Persona que puede participar en capacitaciones.                       |
| Curso        | Capacitación con título, fecha y cupo máximo.                      |
| Inscripción | Vincula un empleado con un curso y registra la fecha de inscripción. |

Un empleado puede asistir a varios cursos y un curso puede tener varios
empleados. La tabla `inscripcion` representa esa relación mediante dos claves
foráneas. La combinación de empleado y curso es única.

## Tecnologías y organización

- **Flask y Blueprints:** rutas de autenticación, empleados, cursos e inscripciones.
- **SQLAlchemy y SQLite:** modelos, consultas y persistencia.
- **Jinja2, Bootstrap y Flask-WTF:** pantallas, formularios y validaciones.
- **Flask-Login y Werkzeug:** sesiones y verificación de contraseñas.
- `app/models.py` define las entidades; `app/servicio_inscripciones.py`
  contiene las reglas de inscripción; `app/templates/` contiene la presentación.

## Prueba rápida

1. Abrir `/empleados/` sin iniciar sesión: debe solicitar acceso.
2. Ingresar, crear dos empleados ficticios y un curso con cupo 1.
3. Inscribir al primero: el curso debe mostrar 1 inscripto y 0 disponibles.
4. Intentar inscribir al segundo: el sistema debe rechazarlo por falta de cupo.
5. Cancelar la primera inscripción: debe volver a quedar 1 lugar disponible.
6. Cerrar sesión y volver a `/empleados/`: debe solicitar acceso nuevamente.

from flask import Flask


def create_app():
    app = Flask(__name__)

    from .principal import principal_bp
    app.register_blueprint(principal_bp)

    return app
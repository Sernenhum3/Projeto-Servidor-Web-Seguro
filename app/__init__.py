
from flask import Flask
from argon2 import PasswordHasher
from argon2.low_level import Type

from .config import Config
from .models.usuario import inicializar_banco


def create_app():
    app = Flask(__name__)

    app.config.from_object(Config)

    if not app.config["SECRET_KEY"]:
        raise RuntimeError(
            "FLASK_SECRET_KEY nao foi configurada."
        )

    if not app.config["AUTH_TOKEN_SECRET"]:
        raise RuntimeError(
            "AUTH_TOKEN_SECRET nao foi configurada."
        )

    # Configuracao do Argon2id selecionada nas medicoes.
    hasher = PasswordHasher(
        time_cost=app.config["ARGON2_TIME_COST"],
        memory_cost=app.config["ARGON2_MEMORY_COST"],
        parallelism=app.config["ARGON2_PARALLELISM"],
        hash_len=app.config["ARGON2_HASH_LENGTH"],
        salt_len=app.config["ARGON2_SALT_LENGTH"],
        type=Type.ID
    )

    app.extensions["password_hasher"] = hasher

    # Inicializa o banco SQLite.
    with app.app_context():
        inicializar_banco()

    from .routes.autenticacao import autenticacao

    app.register_blueprint(autenticacao)

    return app

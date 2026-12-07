
from flask import Flask
from argon2 import PasswordHasher
from argon2.low_level import Type
from .models.arquivo import inicializar_tabela_arquivos

from .config import Config
from .models.usuario import inicializar_banco


def create_app():
    app = Flask(__name__)

    app.config.from_object(Config)

    # Verifica a chave de sessao Flask.
    if not app.config["SECRET_KEY"]:
        raise RuntimeError(
            "FLASK_SECRET_KEY nao foi configurada."
        )

    # Verifica a chave de autenticacao HMAC.
    if not app.config["AUTH_TOKEN_SECRET"]:
        raise RuntimeError(
            "AUTH_TOKEN_SECRET nao foi configurada."
        )

    # Verifica a chave mestra AES-256-GCM.
    chave_mestra_hex = app.config["FILE_MASTER_KEY"]

    if not chave_mestra_hex:
        raise RuntimeError(
            "FILE_MASTER_KEY nao foi configurada."
        )

    try:
        chave_mestra = bytes.fromhex(chave_mestra_hex)

    except ValueError:
        raise RuntimeError(
            "FILE_MASTER_KEY possui formato invalido."
        )

    if len(chave_mestra) != 32:
        raise RuntimeError(
            "FILE_MASTER_KEY deve possuir exatamente 256 bits."
        )

    # Disponibiliza a chave mestra para os servicos da aplicacao.
    app.extensions["file_master_key"] = chave_mestra

    # Cria o diretorio de armazenamento de arquivos.
    app.config["FILE_STORAGE_PATH"].mkdir(
        parents=True,
        exist_ok=True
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
        inicializar_tabela_arquivos()

    # Registra as rotas de autenticacao.
    from .routes.autenticacao import autenticacao
    from .routes.arquivos import arquivos

    app.register_blueprint(autenticacao)
    app.register_blueprint(arquivos)

    return app

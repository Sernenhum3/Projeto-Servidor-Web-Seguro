import sqlite3
from contextlib import closing
from pathlib import Path

from flask import current_app


def inicializar_banco():
    """Cria o banco e a tabela de usuários, caso não existam."""

    caminho = Path(current_app.config["DATABASE_PATH"])
    caminho.parent.mkdir(parents=True, exist_ok=True)

    with closing(sqlite3.connect(caminho)) as conexao:
        conexao.execute("""
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome_usuario TEXT NOT NULL COLLATE NOCASE UNIQUE,
                senha_hash TEXT NOT NULL,
                criado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conexao.commit()


def criar_usuario(nome_usuario, senha_hash):
    """Cadastra um usuário armazenando somente seu hash."""

    caminho = current_app.config["DATABASE_PATH"]

    with closing(sqlite3.connect(caminho)) as conexao:
        try:
            with conexao:
                conexao.execute("""
                    INSERT INTO usuarios (nome_usuario, senha_hash)
                    VALUES (?, ?)
                """, (nome_usuario, senha_hash))

            return True

        except sqlite3.IntegrityError:
            return False


def buscar_usuario(nome_usuario):
    """Procura um usuário pelo nome."""

    caminho = current_app.config["DATABASE_PATH"]

    with closing(sqlite3.connect(caminho)) as conexao:
        conexao.row_factory = sqlite3.Row

        usuario = conexao.execute("""
            SELECT id, nome_usuario, senha_hash, criado_em
            FROM usuarios
            WHERE nome_usuario = ?
        """, (nome_usuario,)).fetchone()

        return usuario

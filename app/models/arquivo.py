
import sqlite3
from contextlib import closing
from pathlib import Path

from flask import current_app


def inicializar_tabela_arquivos():
    """Cria a tabela de metadados dos arquivos."""

    caminho = Path(current_app.config["DATABASE_PATH"])

    with closing(sqlite3.connect(caminho)) as conexao:
        conexao.execute("PRAGMA foreign_keys = ON")

        conexao.execute("""
            CREATE TABLE IF NOT EXISTS arquivos (
                id TEXT PRIMARY KEY,
                usuario_id INTEGER NOT NULL,
                nome_original TEXT NOT NULL,
                criado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (usuario_id)
                    REFERENCES usuarios(id)
                    ON DELETE CASCADE
            )
        """)

        conexao.commit()


def registrar_arquivo(usuario_id, identificador, nome_original):
    """Registra o proprietário e o nome do arquivo criptografado."""

    caminho = current_app.config["DATABASE_PATH"]

    with closing(sqlite3.connect(caminho)) as conexao:
        try:
            with conexao:
                conexao.execute("""
                    INSERT INTO arquivos (
                        id,
                        usuario_id,
                        nome_original
                    )
                    VALUES (?, ?, ?)
                """, (
                    identificador,
                    usuario_id,
                    nome_original
                ))

            return True

        except sqlite3.IntegrityError:
            return False


def listar_arquivos(usuario_id):
    """Lista somente os arquivos pertencentes ao usuário."""

    caminho = current_app.config["DATABASE_PATH"]

    with closing(sqlite3.connect(caminho)) as conexao:
        conexao.row_factory = sqlite3.Row

        arquivos = conexao.execute("""
            SELECT id, nome_original, criado_em
            FROM arquivos
            WHERE usuario_id = ?
            ORDER BY criado_em DESC
        """, (usuario_id,)).fetchall()

        return arquivos


def buscar_arquivo(identificador, usuario_id):
    """Busca um arquivo somente se pertencer ao usuário."""

    caminho = current_app.config["DATABASE_PATH"]

    with closing(sqlite3.connect(caminho)) as conexao:
        conexao.row_factory = sqlite3.Row

        arquivo = conexao.execute("""
            SELECT id, usuario_id, nome_original, criado_em
            FROM arquivos
            WHERE id = ? AND usuario_id = ?
        """, (identificador, usuario_id)).fetchone()

        return arquivo

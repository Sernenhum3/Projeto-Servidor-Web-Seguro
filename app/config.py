
import os
from pathlib import Path
from datetime import timedelta

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent

# Carrega as variáveis locais do arquivo .env.
load_dotenv(BASE_DIR / ".env")


class Config:
    SECRET_KEY = os.getenv("FLASK_SECRET_KEY")
    AUTH_TOKEN_SECRET = os.getenv("AUTH_TOKEN_SECRET")

    # Token próprio de autenticação HMAC.
    AUTH_TOKEN_COOKIE_NAME = "aurora_auth"
    AUTH_TOKEN_MAX_AGE = 1800

    DATABASE_PATH = BASE_DIR / "instance" / "usuarios.db"

    # Parâmetros selecionados nas medições Argon2id.
    ARGON2_TIME_COST = 8
    ARGON2_MEMORY_COST = 65536
    ARGON2_PARALLELISM = 2
    ARGON2_HASH_LENGTH = 32
    ARGON2_SALT_LENGTH = 16

    # Proteção do cookie de sessão.
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = os.getenv("COOKIE_SECURE", "0") == "1"


    # Expiração da sessão após 30 minutos.
    PERMANENT_SESSION_LIFETIME = timedelta(minutes=30)
    SESSION_REFRESH_EACH_REQUEST = False

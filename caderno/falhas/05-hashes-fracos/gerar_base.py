import hashlib
import json
from pathlib import Path

from argon2 import PasswordHasher

# Diretório deste laboratório
PASTA = Path(__file__).resolve().parent

# Dados exclusivamente fictícios
USUARIO = "usuario-laboratorio"
SENHA = "AuroraLab#2026"

senha_bytes = SENHA.encode("utf-8")

# Gerador Argon2id
argon2 = PasswordHasher()

# Criar os três hashes
registro = {
    "usuario": USUARIO,
    "md5": hashlib.md5(senha_bytes).hexdigest(),
    "sha256_sem_salt": hashlib.sha256(senha_bytes).hexdigest(),
    "argon2id": argon2.hash(SENHA)
}

# Salvar a base sintética
base = {
    "observacao": "Dados totalmente fictícios para fins acadêmicos.",
    "usuarios": [registro]
}

arquivo = PASTA / "base_sintetica.json"

with open(arquivo, "w", encoding="utf-8") as f:
    json.dump(base, f, indent=4, ensure_ascii=False)

print("Base sintética criada com sucesso!")
print("Usuário:", USUARIO)
print("Hashes gerados: MD5, SHA-256 e Argon2id.")
import hashlib
import json
import time
from pathlib import Path

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

PASTA = Path(__file__).resolve().parent

# Carregar a base sintética
with open(PASTA / "base_sintetica.json", encoding="utf-8") as arquivo:
    registro = json.load(arquivo)["usuarios"][0]

# Dicionário pequeno, contendo apenas candidatos fictícios
dicionario = [
    "PortalAurora#2026",
    "ClinicaLab#2026",
    "SegurancaTeste#2026",
    "AuroraLab#2026"
]

argon2 = PasswordHasher()


def medir(nome, verificacao):
    tentativas = 0
    encontrado = False

    inicio = time.perf_counter()

    for candidato in dicionario:
        tentativas += 1

        if verificacao(candidato):
            encontrado = True
            break

    duracao = time.perf_counter() - inicio
    taxa = tentativas / duracao if duracao > 0 else 0

    print(f"\nAlgoritmo: {nome}")
    print(f"Tentativas: {tentativas}")
    print(f"Tempo: {duracao:.6f} segundos")
    print(f"Tentativas por segundo: {taxa:.2f}")
    print(f"Candidato encontrado: {'Sim' if encontrado else 'Não'}")


# Verificação MD5
medir(
    "MD5",
    lambda senha: hashlib.md5(
        senha.encode()
    ).hexdigest() == registro["md5"]
)

# Verificação SHA-256
medir(
    "SHA-256 sem salt",
    lambda senha: hashlib.sha256(
        senha.encode()
    ).hexdigest() == registro["sha256_sem_salt"]
)

# Verificação Argon2id
def verificar_argon2(senha):
    try:
        return argon2.verify(registro["argon2id"], senha)
    except VerifyMismatchError:
        return False


medir("Argon2id", verificar_argon2)
print("\n=== RETESTE APÓS A CORREÇÃO: ARGON2ID ===")

senha_correta = "AuroraLab#2026"
senha_incorreta = "Senha-que-nao-corresponde"

print("Senha correta aceita:", verificar_argon2(senha_correta))
print(
    "Senha incorreta rejeitada:",
    not verificar_argon2(senha_incorreta)
)
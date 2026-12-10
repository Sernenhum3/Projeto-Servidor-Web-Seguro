import csv
import hashlib
import json
from pathlib import Path
from statistics import median
from time import perf_counter

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from argon2.low_level import Type


PASTA = Path(__file__).resolve().parent

# Configuração das medições
NUM_AMOSTRAS = 20
DURACAO_MINIMA = 0.25

# Carregar a base exclusivamente sintética
with open(PASTA / "base_sintetica.json", encoding="utf-8") as arquivo:
    registro = json.load(arquivo)["usuarios"][0]

# Candidatos fictícios utilizados nos testes
dicionario = [
    "PortalAurora#2026",
    "ClinicaLab#2026",
    "SegurancaTeste#2026",
    "AuroraLab#2026"
]

# Mesmos parâmetros Argon2id da versão estável
argon2 = PasswordHasher(
    time_cost=8,
    memory_cost=65536,
    parallelism=2,
    hash_len=32,
    salt_len=16,
    type=Type.ID
)


# Verificação MD5
def verificar_md5(senha):
    return hashlib.md5(
        senha.encode("utf-8")
    ).hexdigest() == registro["md5"]


# Verificação SHA-256
def verificar_sha256(senha):
    return hashlib.sha256(
        senha.encode("utf-8")
    ).hexdigest() == registro["sha256_sem_salt"]


# Verificação Argon2id
def verificar_argon2(senha):
    try:
        return argon2.verify(registro["argon2id"], senha)
    except VerifyMismatchError:
        return False


# Medir uma amostra com duração mínima
def medir_amostra(verificacao):
    tentativas = 0
    passagens = 0
    encontrado = False

    inicio = perf_counter()

    while perf_counter() - inicio < DURACAO_MINIMA:
        passagens += 1
        encontrado_nesta_passagem = False

        for candidato in dicionario:
            tentativas += 1

            if verificacao(candidato):
                encontrado_nesta_passagem = True
                break

        encontrado = encontrado or encontrado_nesta_passagem

    duracao = perf_counter() - inicio
    taxa = tentativas / duracao

    return {
        "tentativas": tentativas,
        "passagens": passagens,
        "duracao": duracao,
        "taxa": taxa,
        "encontrado": encontrado
    }


algoritmos = [
    ("MD5", verificar_md5),
    ("SHA-256 sem salt", verificar_sha256),
    ("Argon2id", verificar_argon2)
]

resultados = []

# Aquecimento inicial
for nome, verificacao in algoritmos:
    verificacao("AuroraLab#2026")


# Executar 20 amostras por algoritmo
for nome, verificacao in algoritmos:
    print(f"\n=== {nome} ===")

    taxas = []

    for numero in range(1, NUM_AMOSTRAS + 1):
        amostra = medir_amostra(verificacao)

        taxas.append(amostra["taxa"])

        resultados.append({
            "algoritmo": nome,
            "amostra": numero,
            "tentativas": amostra["tentativas"],
            "passagens": amostra["passagens"],
            "duracao_s": round(amostra["duracao"], 6),
            "tentativas_por_segundo": round(amostra["taxa"], 2)
        })

        print(
            f"Amostra {numero:02d}: "
            f"{amostra['tentativas']} tentativas | "
            f"{amostra['duracao']:.4f} s | "
            f"{amostra['taxa']:.2f} tentativas/s"
        )

    print(f"Mediana: {median(taxas):.2f} tentativas/s")


# Salvar resultados em CSV
arquivo_csv = PASTA / "medicoes_repetidas.csv"

with arquivo_csv.open("w", newline="", encoding="utf-8") as arquivo:
    campos = [
        "algoritmo",
        "amostra",
        "tentativas",
        "passagens",
        "duracao_s",
        "tentativas_por_segundo"
    ]

    escritor = csv.DictWriter(arquivo, fieldnames=campos)
    escritor.writeheader()
    escritor.writerows(resultados)


# Reteste funcional do Argon2id
print("\n=== RETESTE FUNCIONAL: ARGON2ID ===")

senha_correta = "AuroraLab#2026"
senha_incorreta = "Senha-que-nao-corresponde"

print("Senha correta aceita:", verificar_argon2(senha_correta))
print(
    "Senha incorreta rejeitada:",
    not verificar_argon2(senha_incorreta)
)

print(f"\nMedições salvas em: {arquivo_csv}")
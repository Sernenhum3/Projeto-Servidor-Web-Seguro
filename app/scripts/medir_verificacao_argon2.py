
from pathlib import Path
from statistics import median
from time import perf_counter

from argon2 import PasswordHasher
from argon2.low_level import Type


# Mesmos parametros escolhidos nas 24 combinacoes.
hasher = PasswordHasher(
    time_cost=8,
    memory_cost=65536,
    parallelism=2,
    hash_len=32,
    salt_len=16,
    type=Type.ID
)

# Senha sintetica, usada somente nesta medicao.
senha_teste = "senha-sintetica-para-medir-verificacao"

# Cria um hash de teste.
hash_armazenado = hasher.hash(senha_teste)

# Aquecimento inicial, fora das medicoes.
hasher.verify(hash_armazenado, senha_teste)

medicoes = []

# Mede cinco verificacoes da senha.
for numero in range(20):
    inicio = perf_counter()

    resultado = hasher.verify(hash_armazenado, senha_teste)

    duracao = (perf_counter() - inicio) * 1000

    if not resultado:
        raise RuntimeError("Falha na verificacao da senha.")

    medicoes.append(duracao)

    print(f"Verificacao {numero + 1}: {duracao:.3f} ms")

tempo_mediano = median(medicoes)
print(f"Menor tempo: {min(medicoes):.3f} ms")
print(f"Maior tempo: {max(medicoes):.3f} ms")

print("\nRESULTADO")
print(f"Tempo mediano de verificacao: {tempo_mediano:.3f} ms")
print(f"Meta do professor: aproximadamente 150 ms")

# Salva as evidencias.
arquivo = (
    Path(__file__).resolve().parents[2]
    / "caderno"
    / "medicao-verificacao-argon2.csv"
)

with arquivo.open("w", encoding="utf-8") as saida:
    saida.write("verificacao,tempo_ms\n")

    for numero, tempo in enumerate(medicoes, start=1):
        saida.write(f"{numero},{tempo:.3f}\n")

print(f"Medicoes salvas em: {arquivo}")

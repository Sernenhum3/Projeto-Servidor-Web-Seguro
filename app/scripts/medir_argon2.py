
import csv
import platform
from itertools import product
from pathlib import Path
from statistics import median
from time import perf_counter

from argon2 import PasswordHasher
from argon2.low_level import Type


# Configurações da Ficha 01
TEMPO_ALVO_MS = 150

TEMPOS = [1, 2, 3, 4, 5, 6, 7, 8]
MEMORIAS = [32768, 49152, 65536]
THREADS = [2]

REPETICOES = 3

# Senha sintética usada apenas nas medições.
SENHA_TESTE = "senha-sintetica-para-medicao-argon2"

resultados = []

print("MEDICAO DE DESEMPENHO - ARGON2ID")
print("=" * 65)
print("Sistema:", platform.platform())
print("Processador:", platform.processor())
print("Processadores logicos:", __import__("os").cpu_count())
print("Alvo:", TEMPO_ALVO_MS, "ms")
print("=" * 65)

for tempo, memoria, threads in product(TEMPOS, MEMORIAS, THREADS):

    hasher = PasswordHasher(
        time_cost=tempo,
        memory_cost=memoria,
        parallelism=threads,
        hash_len=32,
        salt_len=16,
        type=Type.ID
    )

    medicoes = []

    for _ in range(REPETICOES):
        inicio = perf_counter()

        # O hash gera um salt aleatorio automaticamente.
        hasher.hash(SENHA_TESTE)

        duracao = (perf_counter() - inicio) * 1000
        medicoes.append(duracao)

    resultado = {
        "time_cost": tempo,
        "memory_cost_kib": memoria,
        "parallelism": threads,
        "mediana_ms": round(median(medicoes), 3),
        "amostras_ms": ";".join(
            f"{valor:.3f}" for valor in medicoes
        )
    }

    resultados.append(resultado)

    print(
        f"t={tempo} | "
        f"m={memoria} KiB | "
        f"p={threads} | "
        f"mediana={resultado['mediana_ms']} ms"
    )


# Seleciona a combinacao mais proxima de 150 ms.
melhor = min(
    resultados,
    key=lambda item: abs(
        item["mediana_ms"] - TEMPO_ALVO_MS
    )
)

# Salva as medicoes para o caderno de laboratorio.
raiz = Path(__file__).resolve().parents[2]
arquivo_csv = raiz / "caderno" / "medicoes-argon2.csv"

with arquivo_csv.open("w", newline="", encoding="utf-8") as arquivo:
    campos = [
        "time_cost",
        "memory_cost_kib",
        "parallelism",
        "mediana_ms",
        "amostras_ms"
    ]

    escritor = csv.DictWriter(
        arquivo,
        fieldnames=campos
    )

    escritor.writeheader()
    escritor.writerows(resultados)


print("\n" + "=" * 65)
print("CONFIGURACAO MAIS PROXIMA DA META")
print("=" * 65)
print("Time cost:", melhor["time_cost"])
print("Memory cost:", melhor["memory_cost_kib"], "KiB")
print("Parallelism:", melhor["parallelism"])
print("Mediana:", melhor["mediana_ms"], "ms")
print("Resultados salvos em:", arquivo_csv)

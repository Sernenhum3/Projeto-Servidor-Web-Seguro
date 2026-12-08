# Falha 05 — Armazenamento inseguro de senhas

## 1. Hipótese

O armazenamento de senhas utilizando MD5 ou SHA-256
sem salt permite verificações muito rápidas de tentativas.

O Argon2id aumenta o custo computacional de cada verificação,
dificultando ataques de adivinhação de senhas.

## 2. Objetivo

Comparar MD5, SHA-256 sem salt e Argon2id
utilizando uma base de dados totalmente sintética.

## 3. Execução

Criar hashes de senhas fictícias e executar um
script local de comparação.

Medir a quantidade de verificações por segundo
para cada algoritmo.

## 4. Evidências

Registrar os hashes gerados, os resultados
das verificações e a velocidade observada.

Base utilizada: dados totalmente fictícios.
Quantidade de candidatos: 4.

Resultados observados:

| Algoritmo | Tempo | Tentativas por segundo |
|-----------|-------|------------------------|
| MD5 | 0,000038 s | 105263,16 |
| SHA-256 sem salt | 0,000030 s | 132013,21 |
| Argon2id | 0,231049 s | 17,31 |

Os três algoritmos encontraram o candidato
correto na quarta tentativa.

## 5. Análise

MD5 e SHA-256 apresentaram verificações muito rápidas,
enquanto Argon2id exigiu mais tempo por tentativa.

O Argon2id utiliza salt e custo computacional,
dificultando a realização de verificações em grande escala.

As medições são ilustrativas e correspondem
a uma única execução com quatro candidatos.

## 6. Conclusão

O experimento demonstrou que hashes rápidos,
como MD5 e SHA-256 sem salt, são inadequados
para armazenamento de senhas.

O Argon2id apresentou maior custo de verificação,
sendo mais apropriado para essa finalidade.
# Falha 05 — Armazenamento inseguro de senhas

## 1. Hipótese

O armazenamento de senhas utilizando MD5 ou SHA-256
sem salt permite verificações muito rápidas.

O Argon2id aumenta o custo computacional de cada
verificação, dificultando tentativas de adivinhação.

## 2. Objetivo

Comparar MD5, SHA-256 sem salt e Argon2id
utilizando uma base de dados totalmente sintética.

## 3. Execução

Foi criada uma base fictícia contendo os hashes
gerados pelos três algoritmos.

Um script em Python realizou quatro verificações
para cada algoritmo e mediu o tempo de execução
e a quantidade de verificações por segundo.

## 4. Evidências

Resultados da primeira execução:

| Algoritmo | Tempo | Tentativas por segundo |
|-----------|-------|------------------------|
| MD5 | 0,000038 s | 105263,16 |
| SHA-256 sem salt | 0,000030 s | 132013,21 |
| Argon2id | 0,231049 s | 17,31 |

Os três algoritmos encontraram o candidato
correto na quarta tentativa.

## 5. Correção

A correção consiste em substituir o armazenamento
baseado em MD5 e SHA-256 simples pelo Argon2id.

O Argon2id utiliza salt e custo computacional
configurável para dificultar verificações em escala.

## 6. Reteste

Foi realizada uma nova execução do comparador.

Resultados observados:

- MD5: 2058,14 tentativas por segundo.
- SHA-256 sem salt: 84033,59 tentativas por segundo.
- Argon2id: 16,60 tentativas por segundo.

Também foram realizadas verificações específicas
com Argon2id:

- Senha correta aceita: True.
- Senha incorreta rejeitada: True.

## 7. Análise e conclusão

MD5 e SHA-256 sem salt apresentaram verificações
mais rápidas que Argon2id.

Os tempos variaram entre as execuções, pois foram
realizadas poucas verificações e as medições são
muito curtas.

O experimento demonstrou a importância de utilizar
um algoritmo próprio para armazenamento de senhas.

O Argon2id foi validado com uma senha correta
e outra incorreta.
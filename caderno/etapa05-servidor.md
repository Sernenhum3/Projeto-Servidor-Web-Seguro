# Falha 05 — Armazenamento inseguro de senhas

**Grupo:** 01 — Clínica Aurora  
**Integrantes:** Krystyan Douglas e Gabriel Siqueira  
**Data:** 07/12/2026

## 1. Hipótese

Comparamos MD5, SHA-256 sem salt e Argon2id em uma base exclusivamente sintética. Nossa hipótese é que funções de hash rápidas permitam uma taxa muito superior de verificações, enquanto o custo configurável de memória e processamento do Argon2id reduza essa taxa.

## 2. Ambiente e preparação

Utilizamos Python, `hashlib` e `argon2-cffi`. O arquivo [`gerar_base.py`](gerar_base.py) cria um usuário fictício e gera os três hashes em [`base_sintetica.json`](base_sintetica.json). O Argon2id utiliza a configuração da Ficha 01 selecionada na etapa de login:

| Parâmetro | Valor |
|---|---:|
| Tipo | Argon2id (`Type.ID`) |
| Memória | 65.536 KiB (64 MiB) |
| Iterações | 8 |
| Paralelismo | 2 |
| Hash | 32 bytes |
| Salt aleatório | 16 bytes |

A representação do hash armazena `m=65536,t=8,p=2`, determinando o custo das verificações. Não utilizamos contas, senhas ou hashes de usuários reais.

## 3. Comandos de execução

A partir da raiz do repositório, com o ambiente Python preparado:

```bash
python caderno/falhas/05-hashes-fracos/gerar_base.py
python caderno/falhas/05-hashes-fracos/comparar_hashes.py
```

O primeiro script cria a base sintética com salt aleatório. O segundo executa as medições e grava o CSV. Para preservar os resultados registrados, uma reprodução deve ser feita em uma cópia de trabalho.

## 4. Metodologia

Realizamos aquecimento inicial e 20 amostras por algoritmo. Cada amostra repete um conjunto de quatro candidatos fictícios até completar pelo menos 0,25 segundo. O candidato correto ocupa a última posição, de modo que cada passagem realiza quatro verificações. A duração efetiva pode superar o limite mínimo, pois cada passagem é concluída integralmente.

Calculamos a taxa dividindo o número de verificações pela duração em segundos e adotamos a mediana das 20 taxas como resultado representativo. O arquivo [`medicoes_repetidas.csv`](medicoes_repetidas.csv) preserva as 60 amostras. Os valores dependem do computador e da carga de execução; não constituem uma estimativa universal de desempenho de recuperação de senhas. O modelo de hardware específico deste ensaio não consta nas medições registradas.

## 5. Evidências e resultados

| Algoritmo | Mediana de tentativas/s |
|---|---:|
| MD5 | 1.345.779,97 |
| SHA-256 sem salt | 1.485.951,67 |
| Argon2id | 5,97 |

O Argon2id apresentou aproximadamente 167,5 ms por tentativa, estimados pelo inverso da taxa mediana arredondada. O resultado é próximo da meta de aproximadamente 150 ms, considerando a variabilidade do ambiente.

## 6. Correção e reteste

Mantivemos o Argon2id com salt aleatório e os parâmetros calibrados no servidor estável, em substituição ao armazenamento direto com MD5 ou SHA-256 sem salt. O script de comparação realiza um reteste funcional:

```text
Senha correta aceita: True
Senha incorreta rejeitada: True
```

O reteste confirmou a verificação da senha correta e a rejeição de uma senha diferente. O CSV demonstra o custo de processamento associado à configuração selecionada.

## 7. Conclusão

Confirmamos que funções rápidas produzem taxas de verificação muito superiores às do Argon2id. A utilização de salt aleatório e custo configurável de memória e processamento dificulta verificações em grande escala, mantendo a autenticação viável no servidor. A metodologia utiliza medições repetidas e mediana para reduzir a influência de variações pontuais.
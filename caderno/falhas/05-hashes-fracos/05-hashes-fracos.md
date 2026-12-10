# Falha 05 — Armazenamento inseguro de senhas

## 1. Hipótese

O armazenamento de senhas com MD5 ou SHA-256 sem salt permite verificações muito rápidas. O Argon2id é uma função própria para derivação de senhas, com custo de memória e processamento configurável, tornando cada verificação mais onerosa.

## 2. Objetivo

Comparar o custo de verificação de MD5, SHA-256 sem salt e Argon2id utilizando exclusivamente uma base de dados sintética, sem dados de usuários reais.

## 3. Preparação da base e parâmetros

O arquivo `gerar_base.py` cria um usuário fictício e gera os três hashes. Na primeira versão do experimento, foi utilizado `PasswordHasher()` sem parâmetros explícitos, que aplicou os valores padrão da biblioteca: memória de 64 MiB, três iterações e paralelismo 4.

Para tornar o ensaio compatível com a configuração selecionada para a versão estável do servidor, o gerador foi corrigido para utilizar explicitamente:

| Parâmetro Argon2id | Valor |
|---|---:|
| Memória (`memory_cost`) | 65.536 KiB (64 MiB) |
| Iterações (`time_cost`) | 8 |
| Paralelismo | 2 |
| Comprimento do hash | 32 bytes |
| Salt | 16 bytes |
| Tipo | Argon2id |

A base sintética foi regenerada. O parâmetro incorporado ao hash foi conferido e apresentou `m=65536,t=8,p=2`.

## 4. Metodologia de medição

A primeira versão do comparador realizava somente quatro verificações por algoritmo em uma única execução. Como MD5 e SHA-256 são muito rápidos, os intervalos medidos eram extremamente curtos e sensíveis às variações do ambiente. Por isso, as duas primeiras execuções apresentaram resultados bastante diferentes e foram tratadas como medições preliminares, não como resultado final.

O comparador foi revisado para realizar 20 amostras por algoritmo. Cada amostra executa o conjunto fixo de quatro candidatos fictícios repetidamente até atingir pelo menos 0,25 segundo. A taxa é calculada dividindo o total de verificações realizadas pela duração efetiva da amostra. Para cada algoritmo, o resultado representativo é a mediana das 20 taxas.

Foi realizado um aquecimento inicial antes das amostras. Os resultados individuais são preservados em `medicoes_repetidas.csv`, com 60 linhas de dados (20 por algoritmo), além do cabeçalho. Como uma amostra termina somente após concluir uma passagem do conjunto de candidatos, sua duração efetiva pode ultrapassar 0,25 segundo, especialmente no Argon2id.

## 5. Resultados

Medianas obtidas nas 20 amostras, no ambiente experimental utilizado:

| Algoritmo | Mediana (tentativas/s) |
|---|---:|
| MD5 | 1.345.779,97 |
| SHA-256 sem salt | 1.485.951,67 |
| Argon2id (64 MiB, t=8, p=2) | 5,97 |

Os valores antigos — MD5: 105.263,16 e 2.058,14; SHA-256: 132.013,21 e 84.033,59; Argon2id: 17,31 e 16,60 tentativas/s — pertencem às duas execuções preliminares com o comparador de quatro verificações e à configuração padrão anterior do Argon2id. Eles não devem ser misturados às medianas finais, pois a configuração e a metodologia foram alteradas.

Os resultados finais mostram que MD5 e SHA-256 sem salt permitem um número muito maior de verificações por segundo do que o Argon2id configurado com os parâmetros escolhidos para o servidor estável. As taxas são específicas do computador e das condições deste ensaio, não valores universais dos algoritmos.

## 6. Reteste funcional

Após a regeneração da base com os parâmetros corrigidos, o comparador também executou verificações funcionais do Argon2id:

- Senha correta aceita: `True`.
- Senha incorreta rejeitada: `True`.

## 7. Conclusão

O experimento evidenciou a diferença de custo entre hashes rápidos, como MD5 e SHA-256 sem salt, e uma função apropriada para armazenamento de senhas, como Argon2id. A configuração de Argon2id foi alinhada à versão estável do servidor: 64 MiB de memória, oito iterações e paralelismo 2.

A repetição de 20 amostras e o uso da mediana reduzem a dependência de uma única medição curta. A base permanece exclusivamente sintética, e o CSV preserva as medições individuais para conferência e reprodução do resultado.

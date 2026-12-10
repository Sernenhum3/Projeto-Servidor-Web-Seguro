# Falha 05 — Armazenamento inseguro de senhas

## 1. Hipótese

O armazenamento de senhas com MD5 ou SHA-256 sem salt permite verificações muito rápidas. O Argon2id é uma função própria para derivação de senhas, com custo de memória e processamento configurável, tornando cada verificação mais onerosa.

## 2. Objetivo

Comparar o custo de verificação de MD5, SHA-256 sem salt e Argon2id utilizando exclusivamente uma base de dados sintética, sem dados de usuários reais.

## 3. Preparação da base e parâmetros

O arquivo `gerar_base.py` cria um usuário fictício e gera os três hashes. O Argon2id foi configurado explicitamente para corresponder à versão estável do servidor:

| Parâmetro Argon2id | Valor |
|---|---:|
| Memória (`memory_cost`) | 65.536 KiB (64 MiB) |
| Iterações (`time_cost`) | 8 |
| Paralelismo | 2 |
| Comprimento do hash | 32 bytes |
| Salt | 16 bytes |
| Tipo | Argon2id |

A base sintética foi regenerada. O hash armazenado foi conferido e apresenta os parâmetros `m=65536,t=8,p=2`. Esses valores ficam registrados na própria representação do hash Argon2id, e são eles que determinam o custo usado durante a verificação.

## 4. Como reproduzir

Execute os comandos a partir da raiz do repositório, com o ambiente Python preparado:

```bash
python caderno/falhas/05-hashes-fracos/gerar_base.py
python caderno/falhas/05-hashes-fracos/comparar_hashes.py
```

O primeiro comando recria `base_sintetica.json`. O segundo executa as medições e grava os resultados individuais em `medicoes_repetidas.csv`. A geração de uma nova base cria um salt Argon2id novo; por isso, uma execução posterior pode produzir pequenas diferenças nas medições e no conteúdo dos arquivos.

## 5. Metodologia de medição

A primeira versão do comparador realizava somente quatro verificações por algoritmo em uma única execução. Como MD5 e SHA-256 são muito rápidos, os intervalos medidos eram curtos e sensíveis às variações do ambiente. Essas medições iniciais foram descartadas como resultado final.

O comparador foi revisado para realizar 20 amostras por algoritmo. Cada amostra repete um conjunto fixo de quatro candidatos fictícios até atingir pelo menos 0,25 segundo. O candidato correspondente à senha sintética fica na última posição; assim, cada passagem realiza as quatro verificações. A taxa é calculada dividindo o total de verificações realizadas pela duração efetiva da amostra. O resultado representativo de cada algoritmo é a mediana das 20 taxas.

Foi realizado um aquecimento inicial antes das amostras. O CSV preserva as 60 medições individuais (20 por algoritmo), além do cabeçalho. Como cada amostra termina somente após concluir uma passagem do conjunto, sua duração pode ultrapassar 0,25 segundo. Isso ocorre principalmente no Argon2id: uma passagem completa, com quatro verificações, levou aproximadamente 0,65 a 0,73 segundo neste ambiente.

**Limite da medição:** os valores representam a taxa observada neste computador, com Python e quatro candidatos fixos. Não são uma estimativa universal da velocidade de quebra de senhas, nem uma comparação de desempenho com GPU ou de ferramentas especializadas.

## 6. Resultados

Medianas obtidas nas 20 amostras, no ambiente experimental utilizado:

| Algoritmo | Mediana (tentativas/s) |
|---|---:|
| MD5 | 1.345.779,97 |
| SHA-256 sem salt | 1.485.951,67 |
| Argon2id (64 MiB, t=8, p=2) | 5,97 |

Os resultados mostram que MD5 e SHA-256 sem salt permitem um número muito maior de verificações por segundo do que o Argon2id configurado com os parâmetros escolhidos para o servidor estável. As taxas são específicas do computador e das condições deste ensaio; não devem ser tratadas como valores universais dos algoritmos.

## 7. Reteste funcional

Após a regeneração da base com os parâmetros corrigidos, o comparador também executou verificações funcionais do Argon2id:

- Senha correta aceita: `True`.
- Senha incorreta rejeitada: `True`.

## 8. Conclusão

O experimento evidenciou a diferença de custo entre hashes rápidos, como MD5 e SHA-256 sem salt, e uma função apropriada para armazenamento de senhas, como Argon2id. A configuração do Argon2id foi alinhada à versão estável do servidor: 64 MiB de memória, oito iterações e paralelismo 2.

A repetição de 20 amostras e o uso da mediana reduzem a dependência de uma única medição curta. A base permanece exclusivamente sintética, e o CSV preserva os resultados individuais para conferência e reprodução do ensaio.

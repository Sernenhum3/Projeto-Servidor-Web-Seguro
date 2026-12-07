
# Etapa 06 — Login com Argon2id

## 1. Identificação

- Projeto: Servidor Web Seguro — Clínica Aurora
- Equipe: Grupo 1
- Data: 06/12/2026
- Sistema operacional: Windows 11
- Processador: Intel Core i5-12450HX
- Processadores lógicos: 12

## 2. Objetivo

Medir o desempenho do Argon2id utilizando diferentes combinações de parâmetros, respeitando os limites da Ficha 01.

A meta definida pelo professor é aproximadamente 150 ms, com memória máxima de 64 MiB e 2 threads.

## 3. Metodologia

Foram avaliadas 24 combinações de parâmetros:

- Time cost: 1 a 8.
- Memory cost: 32, 48 e 64 MiB.
- Parallelism: 2 threads.

Cada combinação foi executada três vezes. A mediana dos tempos foi utilizada para comparar os resultados.

O script utilizado foi:

`app/scripts/medir_argon2.py`

Os resultados completos estão registrados em:

`caderno/medicoes-argon2.csv`

## 4. Configuração selecionada

A combinação mais próxima da meta foi:

| Parâmetro | Valor |
|---|---:|
| Time cost | 8 |
| Memory cost | 65536 KiB |
| Parallelism | 2 |
| Tempo mediano | 157,238 ms |

A diferença em relação à meta de 150 ms foi de aproximadamente 4,8%.

## 5. Conclusão

A aplicação Flask foi implementada com cadastro e login utilizando Argon2id. Os parâmetros selecionados foram aplicados ao processo de criação e verificação de senhas.

Os testes confirmaram o cadastro, a autenticação, a rejeição de senhas incorretas e a geração de hashes diferentes para a mesma senha, devido ao uso de salts aleatórios.

## 6. Medição da verificação de senhas

Foi realizado um segundo teste para medir o tempo de verificação das senhas durante o login.

Foram executadas 20 verificações, após uma execução inicial de aquecimento.

Resultados:

| Indicador | Resultado |
|---|---:|
| Quantidade de verificações | 20 |
| Tempo mediano | 160,388 ms |
| Menor tempo | 155,805 ms |
| Maior tempo | 240,562 ms |
| Meta aproximada | 150 ms |

A medição foi realizada utilizando os mesmos parâmetros selecionados para o cadastro:

- Time cost: 8.
- Memory cost: 65536 KiB.
- Parallelism: 2.

As medições completas foram salvas em `caderno/medicao-verificacao-argon2.csv`.

O tempo mediano ficou aproximadamente 6,9% acima da meta, sendo considerado próximo do objetivo estabelecido na Ficha 01.

## 7. Evidências funcionais

Foram realizados os seguintes testes:

| Teste | Resultado |
|---|---|
| Cadastro de usuário | Aprovado |
| Login com senha correta | Aprovado |
| Login com senha incorreta | Rejeitado |
| Armazenamento de hash Argon2id | Aprovado |
| Hashes diferentes para a mesma senha | Aprovado |
| Parâmetros do Argon2id no banco | Conferidos |
| Integração com Nginx e HTTPS | Aprovado |
| Funcionamento em Docker com Gunicorn | Aprovado |

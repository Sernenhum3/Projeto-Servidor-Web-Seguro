# Experimentos de Falhas Controladas

Esta pasta reúne os experimentos realizados para demonstrar vulnerabilidades de segurança, seus impactos e as respectivas correções.

## Experimentos

| Nº | Experimento | Relatório |
|---|---|---|
| 01 | Certificado inválido | [Relatório](01-certificado-invalido.md) |
| 02 | CA intermediária: `pathLen` e `keyUsage` | [Relatório](02-ca-intermediaria/02-ca-intermediaria.md) |
| 03 | Certificado de cliente revogado | [Relatório](03-cliente-revogado/03-cliente-revogado.md) |
| 04 | Protocolos TLS antigos e cifras fracas | [Relatório](04-tls-fraco/04-tls-fraco.md) |
| 05 | Hashes de senhas: MD5, SHA-256 e Argon2id | [Relatório](05-hashes-fracos/05-hashes-fracos.md) |
| 06 | Reutilização de nonce em AES-GCM | [Relatório](06-nonce-reuso/06-nonce-reuso.md) |
| 07 | Cookies e tokens desprotegidos | [Relatório](07-cookie-token-inseguro/07-cookie-token-inseguro.md) |

## Organização

Cada experimento possui um relatório com a descrição da falha, os testes realizados, os resultados observados e as medidas de correção.

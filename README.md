
# Servidor Web Seguro

Projeto academico de Engenharia da Computacao.

## Objetivo
Construir um servidor web protegido por HTTPS,
utilizando TLS 1.3 e uma Autoridade Certificadora propria.

O projeto tambem contempla autenticacao, protecao
de sessoes e criptografia de arquivos.

## Equipe
Grupo 1

## Configuracao
- Dominio: portal.clinica-aurora.lab
- SAN: portal.clinica-aurora.lab
- SAN: www.clinica-aurora.lab
- IP: 10.20.1.10
- CA: ECDSA P-384
- Servidor e cliente: ECDSA P-256
- TLS: 1.3
- Argon2id: aproximadamente 150 ms
- Memoria maxima: 64 MiB
- Threads: 2

## Tecnologias
- OpenSSL
- Docker
- Docker Compose
- Nginx
- Python
- Git e GitHub

## Estrutura
- ca/: Autoridade Certificadora.
- servidor/: Servidor HTTPS.
- app/: Aplicacao web.
- caderno/: Registros de laboratorio.

## Seguranca
- Nao publicar chaves privadas.
- Nao publicar senhas.
- Utilizar dados sinteticos.
- Manter a CA raiz offline.
- Executar falhas somente no ambiente isolado.

## Andamento
- [x] Estrutura inicial
- [x] CA raiz
- [x] CA intermediaria
- [ ] Certificado do servidor
- [ ] Certificado do cliente
- [ ] CRL
- [ ] Servidor HTTPS
- [ ] Login com Argon2id
- [ ] Protecao de sessoes
- [ ] Criptografia de arquivos
- [ ] Sete falhas controladas

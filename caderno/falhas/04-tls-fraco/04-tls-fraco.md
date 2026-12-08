# Falha 04 — Protocolos TLS antigos e cifras fracas

## 1. Hipótese

A habilitação de TLS 1.0, TLS 1.1 e cifras CBC
permite conexões com configurações criptográficas obsoletas.

## 2. Objetivo

Identificar os protocolos e as cifras aceitos
pelo servidor experimental usando testssl.sh.

## 3. Execução

Configurar um Nginx isolado com protocolos antigos
e cifras CBC, sem modificar o servidor principal.

## 4. Resultado inicial

Ferramenta: testssl.sh 3.2.5
Destino: host.docker.internal:9446

Protocolos identificados:

- SSLv2: não oferecido.
- SSLv3: não oferecido.
- TLS 1.0: oferecido (obsoleto).
- TLS 1.1: oferecido (obsoleto).
- TLS 1.2: oferecido.
- TLS 1.3: oferecido.

Cifras CBC identificadas:

- TLS 1.0: AES-128-CBC e AES-256-CBC.
- TLS 1.1: AES-128-CBC e AES-256-CBC.
- TLS 1.2: AES-128-CBC e AES-256-CBC.

O TLS 1.3 apresentou cifras AES-GCM e
ChaCha20-Poly1305.

Conclusão: a configuração experimental permitiu
protocolos antigos e cifras CBC.

## 5. Resultado após a correção

A configuração foi alterada para aceitar exclusivamente TLS 1.3.

Nova varredura com testssl.sh 3.2.5:

- TLS 1.0: não oferecido.
- TLS 1.1: não oferecido.
- TLS 1.2: não oferecido.
- TLS 1.3: oferecido.

Cifras identificadas:

- TLS_CHACHA20_POLY1305_SHA256.
- TLS_AES_128_GCM_SHA256.

Nenhuma cifra CBC foi identificada.

## 6. Conclusão

A comparação demonstrou que a configuração inicial
permitia protocolos antigos e cifras CBC.

Após a correção, o servidor passou a aceitar
exclusivamente TLS 1.3, utilizando cifras modernas.

O resultado foi confirmado pelas duas varreduras
realizadas com testssl.sh 3.2.5.
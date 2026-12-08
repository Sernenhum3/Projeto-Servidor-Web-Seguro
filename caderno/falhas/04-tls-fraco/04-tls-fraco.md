# Falha 04 — Protocolos TLS antigos e cifras fracas

## 1. Hipótese

A habilitação de TLS 1.0, TLS 1.1 e cifras CBC permite conexões com configurações criptográficas obsoletas.

## 2. Execução

Foi criado um Nginx experimental isolado, utilizando uma configuração que permitia TLS 1.0, TLS 1.1, TLS 1.2 e TLS 1.3.

Também foram habilitadas cifras CBC para demonstrar a diferença entre as configurações.

Os testes foram realizados com testssl.sh 3.2.5, na porta 9446, sem modificar o servidor principal.

## 3. Evidências e resultados iniciais

Ferramenta: testssl.sh 3.2.5.

Destino: host.docker.internal:9446.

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

O TLS 1.3 apresentou cifras AES-GCM e ChaCha20-Poly1305.

Conclusão: a configuração experimental permitiu protocolos antigos e cifras CBC.

## 4. Correção

A configuração do Nginx experimental foi substituída por uma configuração segura.

Foram realizadas as seguintes alterações:

- Permitir exclusivamente TLS 1.3.
- Utilizar TLS_AES_128_GCM_SHA256.
- Utilizar TLS_CHACHA20_POLY1305_SHA256.
- Configurar as curvas X25519 e secp256r1.

A configuração corrigida foi salva em nginx-seguro.conf.

O servidor principal permaneceu inalterado.

## 5. Reteste

Foi executada uma nova varredura com testssl.sh 3.2.5, utilizando o mesmo destino experimental.

Protocolos identificados:

- TLS 1.0: não oferecido.
- TLS 1.1: não oferecido.
- TLS 1.2: não oferecido.
- TLS 1.3: oferecido.

Cifras identificadas:

- TLS_CHACHA20_POLY1305_SHA256.
- TLS_AES_128_GCM_SHA256.

Nenhuma cifra CBC foi identificada.

Resultado: a configuração corrigida aceitou exclusivamente TLS 1.3 e apresentou somente as cifras configuradas.

## 6. Conclusão geral

O experimento demonstrou que a configuração inicial permitia protocolos antigos e cifras CBC.

Após a correção, o servidor experimental passou a aceitar exclusivamente TLS 1.3, utilizando cifras modernas.

A comparação foi confirmada pelas duas varreduras realizadas com testssl.sh 3.2.5.
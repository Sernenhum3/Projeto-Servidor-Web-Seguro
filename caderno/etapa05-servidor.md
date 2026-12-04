# Etapa 05 — Configuração e validação do servidor HTTPS

## 1. Identificação

- Projeto: Servidor Web Seguro — Clínica Aurora
- Equipe: Grupo 1
- Data: 03/12/2026
- Horário: [Preencher]
- Autor: [Nome dos integrantes]

## 2. Objetivo

Configurar o servidor web Nginx em um contêiner Docker, utilizando o certificado digital emitido pela CA intermediária.

O servidor deve aceitar conexões HTTPS utilizando TLS 1.3 e redirecionar automaticamente as conexões HTTP para HTTPS.

## 3. Configuração do Docker

Foi utilizado o Docker Compose com a imagem `nginx:stable-alpine`.

O serviço disponibiliza as portas:

- 80: HTTP.
- 443: HTTPS.

Os arquivos de configuração, certificados e página HTML são montados no contêiner como somente leitura.

## 4. Configuração do Nginx

Foi criado o arquivo `servidor/nginx/nginx.conf`.

As principais configurações utilizadas foram:

- Redirecionamento HTTP para HTTPS.
- TLS 1.3 como única versão permitida.
- Curvas criptográficas X25519 e secp256r1.
- Certificado do servidor acompanhado do certificado intermediário.
- Chave privada do servidor armazenada separadamente.
- Desativação da identificação detalhada da versão do Nginx.
- Configuração de sessões TLS.

## 5. Inicialização e validação

O ambiente foi iniciado com:

```bash
docker compose up -d
```

A situação do contêiner foi verificada com:

```bash
docker compose ps
```

Também foi realizada a verificação da configuração:

```bash
docker compose exec nginx nginx -t
```

Resultado observado:

- Sintaxe da configuração correta.
- Teste de configuração bem-sucedido.
- Contêiner em execução.

## 6. Teste do redirecionamento HTTP

Foi executado:

```bash
curl -I http://127.0.0.1
```

Resultado observado:

- Código HTTP 301 Moved Permanently.
- Redirecionamento para HTTPS.

## 7. Teste do certificado e TLS 1.3

Foi utilizada a ferramenta OpenSSL para verificar a conexão:

```bash
openssl s_client \
-connect 127.0.0.1:443 \
-servername portal.clinica-aurora.lab \
-tls1_3 \
-CAfile ca/raiz/root-ca.crt \
-verify_hostname portal.clinica-aurora.lab \
-verify_return_error \
< /dev/null
```

Resultado observado:

- Protocolo TLSv1.3.
- Certificado do servidor validado.
- Cadeia de confiança aprovada.
- Nome do servidor verificado.
- Código de verificação 0 (ok).

## 8. Testes das cifras criptográficas

Na primeira conexão TLS realizada antes da restrição das cifras,
foi negociada TLS_AES_256_GCM_SHA384.

Essa cifra não pertence à Ficha 01 do Grupo 1.

Após a alteração da configuração do Nginx, foram permitidas
somente as seguintes cifras:

1. TLS_AES_128_GCM_SHA256
2. TLS_CHACHA20_POLY1305_SHA256

As duas cifras permitidas foram testadas individualmente
com OpenSSL.

Resultados:

- TLS_AES_128_GCM_SHA256: conexão estabelecida.
- TLS_CHACHA20_POLY1305_SHA256: conexão estabelecida.

Em ambos os testes, a verificação do certificado retornou
Verify return code: 0 (ok).

Ainda será realizado um teste negativo para comprovar
a recusa de cifras não permitidas.

## 9. Teste da página HTTPS

A página inicial foi acessada utilizando o certificado raiz como autoridade confiável.

Também foi necessário utilizar `--ssl-no-revoke` no curl do Windows para evitar que a verificação de revogação do Schannel impedisse o teste local.

A página HTML da Clínica Aurora foi recebida corretamente.

## 10. HSTS

Foi verificada a presença do cabeçalho HTTP Strict Transport Security (HSTS).

O cabeçalho orienta os navegadores a utilizar HTTPS durante o período configurado.

## 11. Evidências

Adicionar capturas de tela dos seguintes resultados:

1. Contêiner Nginx em execução.
2. Teste `nginx -t`.
3. Redirecionamento HTTP para HTTPS.
4. Negociação TLS 1.3.
5. Teste das três cifras.
6. Página HTTPS da Clínica Aurora.
7. Cabeçalho HSTS.

## 12. Conclusão

Os testes demonstraram que o servidor Nginx está funcionando em ambiente Docker, utilizando HTTPS com TLS 1.3.

A cadeia de certificados foi validada e as três cifras previstas nos testes foram negociadas corretamente.

O redirecionamento HTTP para HTTPS e o cabeçalho HSTS também foram verificados.

A autenticação mútua TLS (mTLS) ainda deverá ser configurada e testada em uma etapa posterior.

## Testes de autenticação mútua (mTLS)

### Objetivo

Verificar se o servidor permite acesso às páginas públicas
sem certificado de cliente e exige um certificado válido
para acessar a área administrativa.

### Teste 1 — Página pública sem certificado

Foi realizado um acesso HTTPS à página inicial sem
apresentar certificado de cliente.

Resultado: HTTP 200 OK.

Conclusão: a página pública permanece acessível.

### Teste 2 — Área administrativa sem certificado

Foi realizada uma requisição para /admin/ sem apresentar
um certificado de cliente.

Resultado: HTTP 403 Forbidden.

Conclusão: o servidor bloqueou corretamente o acesso
administrativo sem autenticação por certificado.

### Teste 3 — Área administrativa com certificado válido

Foi utilizada a ferramenta OpenSSL para estabelecer
uma conexão TLS 1.3 apresentando:

- Certificado do cliente: client.crt
- Chave privada: client.key
- Certificado da CA intermediária.

A cadeia do certificado do servidor foi validada pela
CA raiz.

A requisição GET /admin/ foi enviada pela conexão TLS.

Resultado: HTTP 200 OK.

Conclusão: o acesso administrativo foi autorizado
quando apresentado um certificado válido.

### Resultado geral

Os três testes demonstraram o funcionamento da política
de acesso baseada em certificados digitais.

A página pública aceita clientes sem certificado,
enquanto a área administrativa exige autenticação
mútua TLS.

### Evidências

Adicionar capturas de tela dos três resultados:

1. Acesso público sem certificado.
2. Acesso administrativo bloqueado (403).
3. Acesso administrativo autorizado (200).

Observação: a verificação de CRL ainda será implementada
e testada em uma etapa posterior.


## 4. O que falta?

O mTLS já passou nos três testes de acesso. Entretanto, ainda precisamos implementar a CRL, que é exigida pelo professor junto à proteção administrativa. <FileCite ref="turn0file0" line_range_start={53} line_range_end={57} /> <FileCite ref="turn0file0" line_range_start={68} line_range_end={73} />

Nossa próxima etapa será justamente a **CRL — Certificate Revocation List**.

Depois de salvar os dois documentos, execute:

```bash
git status --short
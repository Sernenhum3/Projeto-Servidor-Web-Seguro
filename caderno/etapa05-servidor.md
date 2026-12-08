# Etapa 05 — Configuração e validação do servidor HTTPS

## 1. Identificação

- Projeto: Servidor Web Seguro — Clínica Aurora
- Equipe: Grupo 1
- Data: 07/12/2026 ás 23:27h
- Autor: Krystyan Douglas e Gabriel Siqueira.

## 2. Objetivo

Configurar o servidor web Nginx em um contêiner Docker, utilizando certificados emitidos pela hierarquia de CAs do projeto.

O servidor deve aceitar conexões HTTPS exclusivamente com TLS 1.3, aplicar as cifras criptográficas definidas pelo grupo e proteger a área administrativa com autenticação mútua TLS (mTLS).

## 3. Configuração do Docker

Foi utilizado o Docker Compose com a imagem `nginx:stable-alpine`.

O serviço disponibiliza as portas:

- 80: HTTP.
- 443: HTTPS.

Os arquivos de configuração, certificados e conteúdos necessários são disponibilizados ao contêiner por meio de volumes.

## 4. Configuração do Nginx

Foi criado o arquivo `servidor/nginx/nginx.conf`.

Principais configurações:

- Redirecionamento HTTP para HTTPS.
- TLS 1.3 como única versão permitida.
- Cifras permitidas: `TLS_AES_128_GCM_SHA256` e `TLS_CHACHA20_POLY1305_SHA256`.
- Curvas criptográficas X25519 e secp256r1.
- Certificado do servidor acompanhado do certificado intermediário.
- Chave privada armazenada separadamente.
- Desativação da identificação detalhada da versão do Nginx.
- Configuração de sessões TLS.
- Cabeçalho HSTS com validade de 31.536.000 segundos.
- Solicitação de certificado de cliente para autenticação mTLS.
- Verificação da CRL para rejeitar certificados revogados.

## 5. Inicialização e validação

Inicialização do ambiente:

```bash
docker compose up -d
```

Verificação dos contêineres:

```bash
docker compose ps
```

Verificação da configuração do Nginx:

```bash
docker compose exec nginx nginx -t
```

**Resultados:**

- Contêineres em execução.
- Sintaxe da configuração correta.
- Teste de configuração bem-sucedido.

## 6. Teste do redirecionamento HTTP

Foi realizado o teste:

```bash
curl -I http://portal.clinica-aurora.lab
```

**Resultado:** HTTP 301 Moved Permanently, redirecionando para HTTPS.

## 7. Teste do certificado e TLS 1.3

Foi utilizada a ferramenta OpenSSL:

```bash
openssl s_client \
-connect portal.clinica-aurora.lab:443 \
-servername portal.clinica-aurora.lab \
-tls1_3 \
-CAfile ca/raiz/root-ca.crt \
-verify_hostname portal.clinica-aurora.lab \
-verify_return_error \
< /dev/null
```

**Resultados:**

- Conexão TLS 1.3 estabelecida.
- Certificado do servidor validado.
- Cadeia de confiança aprovada.
- Nome do servidor verificado.
- Código de verificação 0 (ok).

## 8. Testes das cifras criptográficas

Após a configuração das cifras permitidas, foram realizados testes individuais com OpenSSL.

Cifras autorizadas:

1. `TLS_AES_128_GCM_SHA256`
2. `TLS_CHACHA20_POLY1305_SHA256`

**Resultados:**

- TLS_AES_128_GCM_SHA256: conexão estabelecida.
- TLS_CHACHA20_POLY1305_SHA256: conexão estabelecida.

O teste `testssl.sh` também confirmou que somente essas duas cifras TLS 1.3 são oferecidas pelo servidor.

## 9. Teste de rejeição do TLS 1.2

Foi realizada uma tentativa de conexão utilizando TLS 1.2:

```bash
openssl s_client \
-connect portal.clinica-aurora.lab:443 \
-servername portal.clinica-aurora.lab \
-tls1_2 \
-brief \
< /dev/null
```

**Resultado:** conexão recusada, com alerta `protocol version` (alerta TLS 70).

Conclusão: o servidor aceita TLS 1.3 e rejeita versões anteriores.

## 10. Teste de acesso HTTPS e HSTS

A página inicial foi acessada utilizando a CA raiz como autoridade confiável.

O teste com `testssl.sh` identificou que a rota inicial responde com HTTP 302, redirecionando para `/login`.

Também foi confirmada a presença do cabeçalho:

```text
Strict-Transport-Security: max-age=31536000
```

O cabeçalho determina que o navegador utilize HTTPS durante o período configurado.

## 11. Autenticação mútua TLS (mTLS)

### Objetivo

Permitir o acesso público sem certificado de cliente e exigir um certificado válido para acessar a área administrativa.

A configuração utiliza a CA confiável, a cadeia de CRLs e a validação do certificado de cliente nas rotas administrativas.

### Teste 1 — Página pública sem certificado

A página inicial foi acessada sem apresentar certificado de cliente.

**Resultado:** acesso sem exigência de certificado de cliente, com redirecionamento HTTP 302 para `/login`.

### Teste 2 — Área administrativa sem certificado

Foi realizada uma requisição para `/admin/` sem apresentar certificado de cliente.

**Resultado:** HTTP 403 Forbidden.

Conclusão: o acesso administrativo foi bloqueado.

### Teste 3 — Área administrativa com certificado válido

Foi utilizada a ferramenta OpenSSL para apresentar o certificado de cliente e sua chave privada.

A requisição para `/admin` retornou:

```text
HTTP/1.1 301 Moved Permanently
Location: https://portal.clinica-aurora.lab/admin/
```

Conclusão: o certificado de cliente foi aceito, e o Nginx realizou o redirecionamento para a rota administrativa com barra final.

### Teste 4 — Certificado revogado

Foi utilizado um certificado de cliente revogado para verificar a aplicação da CRL.

**Resultado:** certificado revogado recusado durante a validação TLS.

Conclusão: a verificação de revogação está funcionando.

## 12. Análise com testssl.sh

Foi utilizada a ferramenta `testssl.sh` versão 3.2.5, executada por meio do Docker.

Para reconhecer a autoridade certificadora privada do projeto, a CA raiz pública foi disponibilizada ao contêiner.

Comando executado no Git Bash:

```bash
MSYS_NO_PATHCONV=1 docker run --rm \
  --add-host=portal.clinica-aurora.lab:host-gateway \
  -v "C:/Projeto-Servidor-Web-Seguro/ca/raiz/root-ca.crt:/tmp/root-ca.crt:ro" \
  ghcr.io/testssl/testssl.sh \
  --add-ca /tmp/root-ca.crt \
  portal.clinica-aurora.lab:443
```

**Resultados da análise:**

| Verificação | Resultado |
|---|---|
| TLS 1.3 | Aprovado |
| TLS 1.2 e versões anteriores | Não oferecidos |
| Cifras permitidas | Duas identificadas |
| Curvas criptográficas | X25519 e prime256v1 |
| Cadeia de confiança | OK |
| HSTS | Presente |
| Vulnerabilidades verificadas | Não detectadas |

**Resultado geral:**

- Pontuação: 96.
- Classificação: A+.
- Cadeia de confiança: OK.

A primeira análise apresentou uma cadeia incompleta porque a CA raiz privada não estava disponível para o scanner. Após fornecer o certificado raiz com `--add-ca`, a cadeia foi validada e a classificação passou para A+.

Observação: o teste foi realizado na página pública `/`. A autenticação mTLS foi verificada separadamente na rota administrativa.

## 13. Evidências

Adicionar capturas de tela dos seguintes resultados:

1. Contêineres em execução.
2. Teste `nginx -t`.
3. Redirecionamento HTTP para HTTPS.
4. Negociação TLS 1.3.
5. Rejeição do TLS 1.2.
6. Testes das duas cifras permitidas.
7. Acesso HTTPS e cabeçalho HSTS.
8. Acesso administrativo sem certificado (403).
9. Acesso administrativo com certificado válido.
10. Rejeição de certificado revogado.
11. Análise do `testssl.sh`, com classificação A+.

## 14. Conclusão

A configuração do servidor HTTPS foi concluída utilizando Nginx em Docker, TLS 1.3, cifras criptográficas restritas e certificados emitidos pela hierarquia de CAs do projeto.

Os testes confirmaram a validação da cadeia de certificados, o redirecionamento HTTP para HTTPS, a presença de HSTS e a rejeição de versões antigas do TLS.

A autenticação mútua TLS e a verificação de certificados revogados também foram testadas.

A análise realizada com `testssl.sh` apresentou pontuação 96 e classificação A+, após o fornecimento da CA raiz privada ao scanner.

**Conclusão geral:** os testes realizados demonstraram o funcionamento das proteções previstas para o servidor HTTPS da Clínica Aurora.

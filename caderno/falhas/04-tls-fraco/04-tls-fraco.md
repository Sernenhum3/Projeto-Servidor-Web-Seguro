# Falha 04 — Protocolos TLS antigos e cifras fracas

**Grupo:** 01 — Clínica Aurora  
**Integrantes:** Krystyan Douglas e Gabriel Siqueira  
**Data:** 07/12/2026

## 1. Hipótese

Avaliamos a oferta de protocolos TLS legados e suítes CBC. Nossa hipótese é que uma configuração permissiva aceite TLS 1.0, 1.1 e 1.2, além de TLS 1.3, e que a configuração da Ficha 01 volte a recusar todas as versões anteriores ao TLS 1.3 e as cifras CBC.

## 2. Ambiente e execução

Utilizamos Nginx em Docker, com a rede experimental `tls-falha04` e a porta `9446` publicada exclusivamente em `127.0.0.1`. Executamos `testssl.sh` 3.2.5 em outro contêiner da mesma rede. Os arquivos [`nginx-fraco.conf`](nginx-fraco.conf) e [`nginx-seguro.conf`](nginx-seguro.conf) definem as duas configurações. O certificado público e a chave privada local correspondente foram montados somente para leitura. Mantivemos o servidor principal inalterado.

A configuração experimental permite `TLSv1 TLSv1.1 TLSv1.2 TLSv1.3` e inclui suítes ECDHE-ECDSA com AES-CBC. Na correção, mantivemos:

```nginx
ssl_protocols TLSv1.3;
ssl_conf_command Ciphersuites TLS_AES_128_GCM_SHA256:TLS_CHACHA20_POLY1305_SHA256;
ssl_ecdh_curve X25519:secp256r1;
```

## 3. Comandos de execução e reteste

Executamos o procedimento no Git Bash, a partir da raiz da branch experimental. O arquivo local `caderno/falhas/04-tls-fraco/server.key` deve corresponder a `fullchain.crt` e não é versionado.

```bash
# Criar a rede experimental, caso ainda não exista
docker network inspect tls-falha04 >/dev/null 2>&1 || docker network create tls-falha04

# Limpar o contêiner experimental, caso exista
docker rm -f nginx-falha04 >/dev/null 2>&1 || true

# Iniciar a configuração vulnerável
MSYS_NO_PATHCONV=1 docker run -d \
  --name nginx-falha04 \
  --network tls-falha04 \
  -p 127.0.0.1:9446:443 \
  --mount "type=bind,source=$(pwd -W)/caderno/falhas/04-tls-fraco,target=/etc/nginx/certs,readonly" \
  --mount "type=bind,source=$(pwd -W)/caderno/falhas/04-tls-fraco/nginx-fraco.conf,target=/etc/nginx/conf.d/default.conf,readonly" \
  nginx:stable-alpine

# Testar protocolos e cifras
docker run --rm \
  --network tls-falha04 \
  ghcr.io/testssl/testssl.sh:3.2 \
  --protocols --cipher-per-proto nginx-falha04:443

# Substituir pela configuração corrigida
docker rm -f nginx-falha04

MSYS_NO_PATHCONV=1 docker run -d \
  --name nginx-falha04 \
  --network tls-falha04 \
  -p 127.0.0.1:9446:443 \
  --mount "type=bind,source=$(pwd -W)/caderno/falhas/04-tls-fraco,target=/etc/nginx/certs,readonly" \
  --mount "type=bind,source=$(pwd -W)/caderno/falhas/04-tls-fraco/nginx-seguro.conf,target=/etc/nginx/conf.d/default.conf,readonly" \
  nginx:stable-alpine

# Executar novamente a análise
docker run --rm \
  --network tls-falha04 \
  ghcr.io/testssl/testssl.sh:3.2 \
  --protocols --cipher-per-proto nginx-falha04:443

# Encerrar o ambiente experimental
docker rm -f nginx-falha04
docker network rm tls-falha04
```

## 4. Evidências e resultados

| Protocolo | Configuração vulnerável | Configuração corrigida |
|---|---|---|
| SSLv2 / SSLv3 | Não oferecidos | — |
| TLS 1.0 | Oferecido | Não oferecido |
| TLS 1.1 | Oferecido | Não oferecido |
| TLS 1.2 | Oferecido | Não oferecido |
| TLS 1.3 | Oferecido | Oferecido |
| CBC | AES-128-CBC e AES-256-CBC identificados nas versões legadas | Nenhuma identificada |

Na varredura inicial, observamos AES-GCM e ChaCha20-Poly1305 para TLS 1.3. Na varredura corrigida, foram registradas somente `TLS_CHACHA20_POLY1305_SHA256` e `TLS_AES_128_GCM_SHA256`. A tabela consolida os resultados registrados das duas varreduras; as saídas integrais do scanner não integram os arquivos de evidência.

## 5. Correção e reteste

Substituímos a configuração permissiva pela configuração segura e repetimos a análise no mesmo destino `nginx-falha04:443`. A correção restringiu a negociação ao TLS 1.3, com os grupos X25519 e secp256r1 e as duas suítes definidas pela Ficha 01. O reteste registrou a recusa de TLS 1.0, 1.1 e 1.2 e ausência de CBC.

## 6. Conclusão

Confirmamos que a configuração dos protocolos e cifras determina as possibilidades de negociação. TLS 1.0 e 1.1 são obsoletos; TLS 1.2, embora possa ser configurado com segurança em outros contextos, não atende à Ficha 01. A configuração corrigida respeita os requisitos do laboratório.
# Etapa 05 — Configuração e validação do servidor HTTPS

**Projeto:** Servidor Web Seguro — Clínica Aurora  
**Equipe:** Grupo 1 — Krystyan Douglas e Gabriel Siqueira  
**Data:** 06/12/2026

## 2. Objetivo

Configurar o servidor web Nginx em um contêiner Docker, utilizando certificados emitidos pela hierarquia de CAs do projeto.

O servidor deve aceitar conexões HTTPS exclusivamente com TLS 1.3, aplicar as cifras criptográficas definidas pelo grupo e proteger a área administrativa com autenticação mútua TLS (mTLS).

## 3. Configuração do Docker

Utilizamos o Docker Compose com a imagem `nginx:stable-alpine`.

O serviço disponibiliza as portas:

- 80: HTTP.
- 443: HTTPS.

Os arquivos de configuração, certificados, chave privada de servidor e CRLs são disponibilizados ao contêiner por montagens somente leitura (`:ro`). O Flask não publica a porta 5000 no host. As portas 80 e 443 do Nginx não estão explicitamente limitadas ao loopback; manter a rede do laboratório isolada e confirmar o firewall.

## 4. Configuração do Nginx

Criamos o arquivo `servidor/nginx/nginx.conf`.

Principais configurações:

- Redirecionamento HTTP para HTTPS, exceto a rota de publicação `/crl/`.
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

Iniciamos os serviços e validamos a configuração com:

```bash
docker compose config --quiet
docker compose up -d --build
docker compose ps
docker compose exec nginx nginx -t
```

Consulta de logs e encerramento sem apagar os volumes:

```bash
docker compose logs --since=10m flask-app nginx
docker compose logs --tail=30 nginx
docker compose down
```

O encerramento deve ser realizado após os testes. Não utilizar `docker compose down -v` como rotina.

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

Utilizamos a ferramenta OpenSSL:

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

Utilizamos a ferramenta OpenSSL para apresentar o certificado de cliente e sua chave privada.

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

Utilizamos a ferramenta `testssl.sh` versão 3.2.5, executada por meio do Docker.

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

O scanner precisa conhecer o certificado público da CA privada para validar a cadeia. O fullchain deve incluir a intermediária, enquanto a raiz é instalada como âncora de confiança. Após fornecer o certificado raiz com `--add-ca`, a cadeia foi validada e a classificação passou para A+.

Observação: o teste foi realizado na página pública `/`. A autenticação mTLS foi verificada separadamente na rota administrativa.

## 13. Evidências

As verificações da configuração e dos testes de rede abrangem:

1. Contêineres em execução.
2. Teste `nginx -t`.
3. Redirecionamento HTTP para HTTPS, exceto a rota de publicação `/crl/`.
4. Negociação TLS 1.3.
5. Rejeição do TLS 1.2.
6. Testes das duas cifras permitidas.
7. Acesso HTTPS e cabeçalho HSTS.
8. Acesso administrativo sem certificado (403).
9. Acesso administrativo com certificado válido.
10. Rejeição de certificado revogado.
11. Análise do `testssl.sh`, com classificação A+.

## 14. Procedimento complementar de verificação

O procedimento complementar verifica individualmente as cifras e os grupos permitidos, os cabeçalhos HTTPS e o controle de acesso administrativo.

No ambiente do laboratório, configurar os nomes no arquivo `hosts` conforme o README. Importar somente o certificado público da raiz na loja confiável do navegador/sistema; importar o PKCS#12 no perfil autorizado para mTLS. Não desativar a validação TLS. A instalação e o acesso sem aviso devem ser demonstrados no navegador.

```bash
for suite in TLS_AES_128_GCM_SHA256 TLS_CHACHA20_POLY1305_SHA256; do
  openssl s_client -connect portal.clinica-aurora.lab:443 \
    -servername portal.clinica-aurora.lab -tls1_3 -ciphersuites "$suite" \
    -CAfile ca/raiz/root-ca.crt -verify_hostname portal.clinica-aurora.lab \
    -verify_return_error -brief < /dev/null
done
for grupo in X25519 secp256r1; do
  openssl s_client -connect portal.clinica-aurora.lab:443 \
    -servername portal.clinica-aurora.lab -tls1_3 -groups "$grupo" \
    -CAfile ca/raiz/root-ca.crt -verify_hostname portal.clinica-aurora.lab \
    -verify_return_error -brief < /dev/null
done
curl --cacert ca/raiz/root-ca.crt -I https://portal.clinica-aurora.lab/login
curl --cacert ca/raiz/root-ca.crt -i https://portal.clinica-aurora.lab/admin/
curl --cacert ca/raiz/root-ca.crt \
  --cert cliente/certificados/client.crt --key cliente/certificados/private/client.key \
  -i https://portal.clinica-aurora.lab/admin/
```

Os dois primeiros grupos de testes devem negociar somente as opções autorizadas; a varredura completa do testssl.sh deve demonstrar a ausência de opções extras. O acesso sem certificado deve retornar 403; com certificado vigente, espera-se HTTP 200 em `/admin/`. O HTTP 301 em `/admin` confirma o redirecionamento; o HTTP 200 em `/admin/` é o resultado esperado para o acesso final. O último comando pressupõe um curl com suporte a PEM/OpenSSL; se usar Schannel, utilizar o certificado importado na loja do Windows ou o OpenSSL. A validação TLS deve permanecer habilitada e os dados privados devem ser mascarados nas evidências.

## 15. Conclusão

Configuramos o servidor HTTPS utilizando Nginx em Docker, TLS 1.3, cifras criptográficas restritas e certificados emitidos pela hierarquia de CAs do projeto.

Os testes confirmaram a validação da cadeia de certificados, o redirecionamento HTTP para HTTPS, a presença de HSTS e a rejeição de versões antigas do TLS.

A autenticação mútua TLS e a verificação de certificados revogados também foram testadas.

A análise realizada com `testssl.sh` apresentou pontuação 96 e classificação A+, após o fornecimento do certificado público da CA raiz ao scanner.

**Conclusão geral:** os testes realizados demonstraram o funcionamento das proteções previstas para o servidor HTTPS da Clínica Aurora.
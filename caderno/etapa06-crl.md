
# Etapa 06 — Lista de Certificados Revogados (CRL)

## 1. Objetivo

Implementar a revogação de certificados digitais utilizando CRL (Certificate Revocation List), assinadas pela CA intermediária e pela CA raiz.

A CRL combinada é utilizada pelo Nginx para verificar a validade dos certificados apresentados pelos clientes durante a autenticação mTLS.

## 2. Preparação dos bancos de dados

Foram criados bancos separados para as autoridades certificadoras:

- `ca/intermediaria/database/`
- `ca/raiz/database/`

Cada banco utiliza:
- `index.txt`: registros dos certificados.
- `serial`: próximo número de série.
- `crlnumber`: numeração das CRLs.
- `newcerts/`: certificados emitidos.

### Inicialização dos bancos

Na primeira configuração, os bancos foram inicializados com:

- CA intermediária: próximo serial `...D0F`.
- CA raiz: próximo serial `...01EF`.
- Contador inicial das CRLs: `01`.

Os arquivos de controle atuais são mantidos nos respectivos diretórios `database/`. Não reinicializar esses arquivos após a emissão de certificados, pois eles armazenam o estado operacional das autoridades certificadoras.

Os números iniciais foram definidos acima dos números de série já utilizados pelas respectivas autoridades.


## 3. Emitir e revogar um certificado de teste

Gerar a chave privada de teste:

```bash
openssl genpkey -algorithm EC \
-pkeyopt ec_paramgen_curve:prime256v1 \
-out ca/intermediaria/private/revogacao-teste.key
```

Criar a solicitação:

```bash
MSYS_NO_PATHCONV=1 openssl req -new -sha384 \
-key ca/intermediaria/private/revogacao-teste.key \
-out ca/intermediaria/database/revogacao-teste.csr \
-subj "/C=BR/ST=Mato Grosso/O=Clinica Aurora Lab/OU=Grupo 1 - Seguranca de Dados/CN=teste-revogacao.clinica-aurora.lab"
```

Emitir o certificado pela CA intermediária:

```bash
openssl ca -config ca/intermediaria/openssl.cnf \
-in ca/intermediaria/database/revogacao-teste.csr \
-out ca/intermediaria/database/revogacao-teste.crt \
-batch -notext
```

Revogar o certificado:

```bash
openssl ca -config ca/intermediaria/openssl.cnf \
-revoke ca/intermediaria/database/revogacao-teste.crt
```

## 4. Gerar as CRLs

CRL da CA intermediária:

```bash
openssl ca -config ca/intermediaria/openssl.cnf \
-gencrl -out ca/intermediaria/intermediate-ca.crl
```

CRL da CA raiz:

```bash
openssl ca -config ca/raiz/openssl.cnf \
-gencrl -out ca/raiz/root-ca.crl
```

Reunir as duas listas:

```bash
mkdir -p ca/crl

cat ca/intermediaria/intermediate-ca.crl \
ca/raiz/root-ca.crl \
> ca/crl/ca-chain.crl
```

## 5. Validar as CRLs

Verificar a assinatura da CRL intermediária:

```bash
openssl crl -in ca/intermediaria/intermediate-ca.crl \
-noout -verify \
-CAfile ca/intermediaria/intermediate-ca.crt
```

Verificar a assinatura da CRL raiz:

```bash
openssl crl -in ca/raiz/root-ca.crl \
-noout -verify \
-CAfile ca/raiz/root-ca.crt
```

Verificar o cliente válido:

```bash
openssl verify -crl_check_all \
-CAfile ca/raiz/root-ca.crt \
-untrusted ca/intermediaria/intermediate-ca.crt \
-CRLfile ca/crl/ca-chain.crl \
cliente/certificados/client.crt
```

Verificar o certificado revogado:

```bash
openssl verify -crl_check_all \
-CAfile ca/raiz/root-ca.crt \
-untrusted ca/intermediaria/intermediate-ca.crt \
-CRLfile ca/crl/ca-chain.crl \
ca/intermediaria/database/revogacao-teste.crt
```

Resultado esperado:
- Cliente válido: `OK`.
- Certificado revogado: erro 23 (`certificate revoked`).

## 6. Integrar ao Nginx

No `docker-compose.yml`, montar a CRL:

```yaml
- ./ca/crl/ca-chain.crl:/etc/nginx/certs/ca-chain.crl:ro
```

No bloco HTTPS de `servidor/nginx/nginx.conf`, configurar:

```nginx
ssl_crl /etc/nginx/certs/ca-chain.crl;
```

Recriar o container:

```bash
docker compose up -d --force-recreate nginx
```

Validar a configuração:

```bash
docker compose exec nginx nginx -t
```

## 7. Resultados dos testes

| Teste | Resultado |
|---|---|
| Assinatura das CRLs | Aprovado |
| Certificado de cliente válido | HTTP 200 OK |
| Certificado de cliente revogado | HTTP 400 - SSL certificate error |

## 8. Resultado final

A implementação confirmou que o Nginx aceita certificados válidos e rejeita certificados revogados durante a autenticação mTLS.

As chaves privadas permanecem fora do versionamento.

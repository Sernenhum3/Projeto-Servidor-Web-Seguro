# Etapa 06 — Lista de Certificados Revogados (CRL)

## 1. Objetivo

Implementar a revogação de certificados digitais utilizando CRLs (Certificate Revocation Lists), emitidas pela CA raiz e pela CA intermediária.

As listas são utilizadas pelo Nginx para verificar certificados durante a autenticação mTLS.

## 2. Bancos de dados das CAs

Foram configurados bancos separados para cada autoridade certificadora:

- `ca/raiz/database/`
- `ca/intermediaria/database/`

Cada banco mantém os registros de certificados emitidos, números de série e numeração das CRLs.

Os arquivos de controle devem ser preservados, pois armazenam o estado operacional das CAs.

## 3. Emissão e revogação

Foi emitido um certificado de teste pela CA intermediária e, em seguida, realizada sua revogação.

A revogação foi registrada no banco de dados da autoridade certificadora por meio do comando:

```bash
openssl ca -config ca/intermediaria/openssl.cnf \
-revoke ca/intermediaria/database/revogacao-teste.crt
```

## 4. Geração das CRLs

Gerar a CRL da CA intermediária:

```bash
openssl ca -config ca/intermediaria/openssl.cnf \
-gencrl -out ca/intermediaria/intermediate-ca.crl
```

Gerar a CRL da CA raiz:

```bash
openssl ca -config ca/raiz/openssl.cnf \
-gencrl -out ca/raiz/root-ca.crl
```

As duas autoridades utilizam validade de 30 dias, definida por `default_crl_days` nos respectivos arquivos `openssl.cnf`.

As listas foram reunidas em `ca/crl/ca-chain.crl` para utilização pelo Nginx.

## 5. Validação

As assinaturas das duas CRLs foram verificadas com OpenSSL, ambas retornando `verify OK`.

Também foram realizados testes de validação da cadeia:

- Certificado válido: verificação aprovada.
- Certificado revogado: rejeitado com erro 23 (`certificate revoked`).

## 6. Publicação e integração com Nginx

As CRLs são disponibilizadas por HTTP:

- `http://portal.clinica-aurora.lab/crl/root-ca.crl`
- `http://portal.clinica-aurora.lab/crl/intermediate-ca.crl`

Os arquivos são publicados em formato DER no diretório `servidor/site/crl/`.

No Nginx, a CRL combinada é configurada por meio de:

```nginx
ssl_crl /etc/nginx/certs/ca-chain.crl;
```

O arquivo é montado no container como somente leitura.

Após a atualização, as CRLs locais foram comparadas com os arquivos publicados e baixados por HTTP. Ambas as comparações foram aprovadas.

## 7. Resultados

| Teste | Resultado |
|---|---|
| Assinatura das CRLs | Aprovado |
| Certificado válido | Aceito na autenticação TLS |
| Certificado revogado | Rejeitado pelo Nginx (HTTP 400) |
| Publicação HTTP das CRLs | Aprovada |
| Comparação dos arquivos publicados | Aprovada |
| Validade configurada | 30 dias |

O certificado válido também apresentou redirecionamento HTTP 301 ao acessar `/admin`, devido ao redirecionamento para `/admin/`.

## 8. Resultado final

A implementação demonstrou a emissão, revogação, publicação e validação das CRLs.

O Nginx utiliza a lista combinada durante a autenticação mTLS, aceitando certificados válidos e rejeitando certificados revogados.

As chaves privadas permanecem fora do versionamento.
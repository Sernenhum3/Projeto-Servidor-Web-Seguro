# Etapa 04 — Lista de Certificados Revogados (CRL)

**Projeto:** Servidor Web Seguro — Clínica Aurora  
**Equipe:** Grupo 1 — Krystyan Douglas e Gabriel Siqueira  
**Data:** 04/12/2026

## 1. Objetivo

Implementar a revogação de certificados digitais utilizando CRLs (Certificate Revocation Lists), emitidas pela CA raiz e pela CA intermediária.

As listas são utilizadas pelo Nginx para verificar certificados durante a autenticação mTLS.

## 2. Bancos de dados das CAs

Configuramos bancos separados para cada autoridade certificadora:

- `ca/raiz/database/`
- `ca/intermediaria/database/`

Cada banco mantém os registros de certificados emitidos, números de série e numeração das CRLs.

Os arquivos de controle devem ser preservados, pois armazenam o estado operacional das CAs.

## 3. Emissão e revogação

Foi emitido um certificado de teste pela CA intermediária e, em seguida, realizada sua revogação.

Registramos a revogação no banco de dados da autoridade certificadora com o comando abaixo. Cada revogação é registrada uma única vez:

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

Inspecionamos o emissor e os períodos de validade das listas:

```bash
openssl crl -in ca/intermediaria/intermediate-ca.crl -noout -issuer -lastupdate -nextupdate
openssl crl -in ca/raiz/root-ca.crl -noout -issuer -lastupdate -nextupdate
```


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

## 8. Política de atualização

A validade de 30 dias (`default_crl_days = 30`) estabelece o limite de validade da lista, não a frequência real de atualização. O Nginx publica a CRL HTTP com cache de 3600 segundos. As CRLs atuais têm os seguintes períodos UTC:

| CRL | lastUpdate | nextUpdate |
|---|---|---|
| Raiz | 07/12/2026 | 06/01/2027 |
| Intermediária | 07/12/2026 | 06/01/2027 |

Nossa proposta de política de manutenção é conferir diariamente a necessidade de atualização, regenerar a CRL da intermediária a cada 24 horas durante o uso do laboratório e atualizar imediatamente após qualquer revogação. A CRL da raiz deve ser atualizada antes do vencimento ou imediatamente após a revogação da intermediária. A validade de 30 dias oferece margem operacional e a atualização imediata reduz a janela de exposição. O cache HTTP pode atrasar a atualização de consumidores externos. O Nginx utiliza o arquivo local, que precisa ser recarregado após a atualização.

## 9. Procedimento de atualização e verificação

O procedimento de atualização reúne as CRLs assinadas pelas respectivas autoridades, converte as cópias públicas para DER e recarrega o Nginx. A atualização é realizada quando necessária:

```bash
cat ca/intermediaria/intermediate-ca.crl ca/raiz/root-ca.crl > ca/crl/ca-chain.crl
openssl crl -in ca/raiz/root-ca.crl -outform DER -out servidor/site/crl/root-ca.crl
openssl crl -in ca/intermediaria/intermediate-ca.crl -outform DER -out servidor/site/crl/intermediate-ca.crl
docker compose exec nginx nginx -t
docker compose exec nginx nginx -s reload
```

Se a montagem ainda enxergar uma versão antiga após a substituição de arquivos, recriar o contêiner Nginx e verificar novamente; não apagar os dados. Para reteste somente leitura:

```bash
openssl crl -in ca/raiz/root-ca.crl -noout -text
openssl crl -in ca/intermediaria/intermediate-ca.crl -noout -text
openssl crl -in ca/raiz/root-ca.crl -CAfile ca/raiz/root-ca.crt -verify -noout
openssl crl -in ca/intermediaria/intermediate-ca.crl -CAfile ca/intermediaria/intermediate-ca.crt -verify -noout
openssl verify -CAfile ca/raiz/root-ca.crt -untrusted ca/intermediaria/intermediate-ca.crt \
  -CRLfile ca/crl/ca-chain.crl -crl_check_all cliente/certificados/client.crt
openssl verify -CAfile ca/raiz/root-ca.crt -untrusted ca/intermediaria/intermediate-ca.crt \
  -CRLfile ca/crl/ca-chain.crl -crl_check_all ca/intermediaria/database/revogacao-teste.crt
curl --fail -o /tmp/aurora-root-ca.crl http://portal.clinica-aurora.lab/crl/root-ca.crl
curl --fail -o /tmp/aurora-intermediate-ca.crl http://portal.clinica-aurora.lab/crl/intermediate-ca.crl
cmp /tmp/aurora-root-ca.crl servidor/site/crl/root-ca.crl
cmp /tmp/aurora-intermediate-ca.crl servidor/site/crl/intermediate-ca.crl
```

Resultados esperados: cliente vigente `OK`, certificado descartável com erro 23 e cópias publicadas idênticas aos arquivos DER locais. A revogação já registrada não precisa ser repetida.

## 10. Resultado final

A implementação demonstrou a emissão, revogação, publicação e validação das CRLs.

O Nginx utiliza a lista combinada durante a autenticação mTLS, aceitando certificados válidos e rejeitando certificados revogados.

As chaves privadas permanecem fora do versionamento.
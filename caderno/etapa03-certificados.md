# Etapa 03 — Certificados do servidor e do cliente

**Projeto:** Servidor Web Seguro — Clínica Aurora  
**Equipe:** Grupo 1 — Krystyan Douglas e Gabriel Siqueira  
**Data:** 03/12/2026

## 1. Configuração dos certificados

| Campo | Servidor | Cliente |
|---|---|---|
| Arquivo | `servidor/certificados/server.crt` | `cliente/certificados/client.crt` |
| Chave do titular | EC P-256 | EC P-256 |
| Assinatura da emissora | ECDSA-SHA384 | ECDSA-SHA384 |
| Emissor | CA intermediária | CA intermediária |
| EKU | serverAuth | clientAuth |
| Validade | 90 dias | 30 dias |
| Início (UTC) | 07/12/2026 | 07/12/2026 |
| Fim (UTC) | 07/03/2027 | 06/01/2027 |
| Serial | `75298DC03CC48D381C742D830AB77496759F2D10` | `75298DC03CC48D381C742D830AB77496759F2D11` |

Os SANs do servidor são `portal.clinica-aurora.lab`, `www.clinica-aurora.lab` e IP `10.20.1.10`. Ambos os certificados referenciam a CRL da intermediária. O banco das CAs mantém os registros de emissão e revogação.

## 2. Procedimento de emissão

Utilizamos certificados finais emitidos pela CA intermediária. Os procedimentos de emissão a seguir descrevem a geração das chaves, a criação das CSRs e a assinatura dos certificados conforme as configurações do projeto. A geração de novas chaves é realizada somente quando necessária, sem sobrescrever as chaves em uso.

### Servidor

```bash
mkdir -p servidor/certificados/private
openssl genpkey -algorithm EC -pkeyopt ec_paramgen_curve:prime256v1 \
  -out servidor/certificados/private/server.key
openssl req -new -key servidor/certificados/private/server.key \
  -config servidor/certificados/server.cnf -out servidor/certificados/server.csr
openssl ca -config ca/intermediaria/openssl.cnf -extensions v3_server_cert \
  -days 90 -md sha384 -in servidor/certificados/server.csr \
  -out servidor/certificados/server.crt -notext
```

A chave de serviço deve permanecer restrita ao servidor. O Nginx utiliza a chave de serviço para a inicialização não interativa. A seção de emissão da CA define SANs, serverAuth e CRL Distribution Points.

### Cliente

A chave do cliente deve ser gerada e mantida na máquina do usuário. Somente a CSR segue para a CA; o certificado público retorna ao usuário. Nunca transmitir a chave privada à CA.

Geração da chave privada do cliente:

```bash
openssl genpkey -algorithm EC \
  -pkeyopt ec_paramgen_curve:prime256v1 \
  -aes-256-cbc \
  -out cliente/certificados/private/client.key
```

Procedimento de preparação do diretório, emissão do certificado e exportação PKCS#12:

```bash
mkdir -p cliente/certificados/private
# Na máquina do cliente, com a configuração client.cnf disponível:
openssl req -new -key cliente/certificados/private/client.key \
  -config cliente/certificados/client.cnf -out cliente/certificados/client.csr
# Na máquina da CA, após receber somente a CSR:
openssl ca -config ca/intermediaria/openssl.cnf -extensions v3_client_cert \
  -days 30 -md sha384 -in cliente/certificados/client.csr \
  -out cliente/certificados/client.crt -notext
# Na máquina do cliente, após receber o certificado e a intermediária públicos:
openssl pkcs12 -export -inkey cliente/certificados/private/client.key \
  -in cliente/certificados/client.crt -certfile ca/intermediaria/intermediate-ca.crt \
  -out cliente/certificados/client.p12
```

A senha é digitada no prompt. O PKCS#12 inclui material privado e não pode ser versionado.

## 3. Exportação PKCS#12

O certificado do cliente e sua chave privada podem ser importados no navegador por meio do arquivo `cliente/certificados/client.p12`, protegido por senha e excluído do versionamento.

Inspecionamos o pacote PKCS#12 com:

```bash
openssl pkcs12 -info \
  -in cliente/certificados/client.p12 \
  -noout
```

O registro de inspeção do PKCS#12 apresenta MAC SHA-256, PBES2 com PBKDF2, AES-256-CBC, Shrouded Keybag e dois Certificate bags. O arquivo é mantido localmente.

## 4. Cadeia e verificações

Montamos o fullchain na ordem do certificado do servidor seguido do certificado intermediário e verificamos a cadeia:

```bash
openssl x509 -in servidor/certificados/server.crt \
  -noout -subject -issuer -dates -serial

openssl x509 -in servidor/certificados/server.crt -noout -text

cat servidor/certificados/server.crt \
  ca/intermediaria/intermediate-ca.crt \
  > servidor/certificados/fullchain.crt

openssl verify -verbose \
  -CAfile ca/raiz/root-ca.crt \
  -untrusted ca/intermediaria/intermediate-ca.crt \
  servidor/certificados/server.crt

openssl crl2pkcs7 -nocrl \
  -certfile servidor/certificados/fullchain.crt | \
  openssl pkcs7 -print_certs -noout
```

Procedimento de montagem do bundle de confiança para mTLS:

```bash
cat ca/intermediaria/intermediate-ca.crt ca/raiz/root-ca.crt > ca/cliente/ca-bundle.crt
```

Procedimento de verificação de SAN, finalidade e identidade dos certificados (somente leitura):

```bash
openssl x509 -in servidor/certificados/server.crt -noout -text
openssl x509 -in cliente/certificados/client.crt -noout -text
openssl verify -CAfile ca/raiz/root-ca.crt -untrusted ca/intermediaria/intermediate-ca.crt \
  -purpose sslserver -verify_hostname portal.clinica-aurora.lab servidor/certificados/server.crt
openssl verify -CAfile ca/raiz/root-ca.crt -untrusted ca/intermediaria/intermediate-ca.crt \
  -purpose sslserver -verify_hostname www.clinica-aurora.lab servidor/certificados/server.crt
openssl verify -CAfile ca/raiz/root-ca.crt -untrusted ca/intermediaria/intermediate-ca.crt \
  -purpose sslserver -verify_ip 10.20.1.10 servidor/certificados/server.crt
openssl verify -CAfile ca/raiz/root-ca.crt -untrusted ca/intermediaria/intermediate-ca.crt \
  -purpose sslclient cliente/certificados/client.crt
openssl pkcs12 -in cliente/certificados/client.p12 -info -noout
```

Esperado: `OK` em cada verificação de cadeia e identidade. A verificação do SAN IP não comprova que o IP esteja configurado na rede. A última operação exige o arquivo PKCS#12 local.

## 5. Conclusão e evidências

Os certificados públicos do servidor e do cliente apresentam os parâmetros da Ficha 01, incluindo as chaves P-256, as finalidades de autenticação, as validades e a referência à CRL. O arquivo `fullchain.crt` reúne o certificado do servidor e a intermediária, enquanto o `ca-bundle.crt` reúne as autoridades confiáveis para mTLS. Os certificados públicos e suas configurações constituem a evidência da implementação; a exportação PKCS#12 deve ser validada no ambiente do cliente sem divulgar seu conteúdo privado.
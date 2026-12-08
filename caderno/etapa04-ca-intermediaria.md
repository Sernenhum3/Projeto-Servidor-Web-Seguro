# Etapa 04 — Criação da CA intermediária

## 1. Identificação

- Projeto: Servidor Web Seguro — Clínica Aurora
- Grupo: 1
- Autoridade certificadora: CA Intermediária Clínica Aurora Lab
- Certificado público: `ca/intermediaria/intermediate-ca.crt`
- Configuração: `ca/intermediaria/openssl.cnf`
- Chave privada: `ca/intermediaria/private/intermediate-ca.key` (arquivo local, fora do versionamento)

## 2. Objetivo

Criar uma Autoridade Certificadora (CA) intermediária subordinada à CA raiz da Clínica Aurora.

A CA intermediária funciona como uma autoridade de emissão abaixo da raiz. A CA raiz assina o certificado da intermediária; depois, a intermediária emite os certificados finais do servidor e do cliente.

Essa separação evita o uso rotineiro da chave privada da CA raiz. A chave raiz permanece em armazenamento externo/offline, enquanto a chave da intermediária é utilizada nos procedimentos de emissão definidos pelo projeto.

## 3. Parâmetros confirmados

| Parâmetro | Configuração |
|---|---|
| CN | CA Intermediaria Clinica Aurora Lab |
| País (C) | BR |
| Estado (ST) | Mato Grosso |
| Organização (O) | Clinica Aurora Lab |
| Unidade organizacional (OU) | Grupo 1 - Seguranca de Dados |
| Chave pública | EC, curva secp384r1 (P-384) |
| Assinatura do certificado | ECDSA com SHA-384 |
| Validade | 1825 dias (5 anos) |
| Basic Constraints | critical, CA:TRUE, pathlen:0 |
| Key Usage | critical, keyCertSign, cRLSign |
| CRL Distribution Point | `http://portal.clinica-aurora.lab/crl/root-ca.crl` |

Os valores acima foram conferidos no certificado público `intermediate-ca.crt` e no arquivo de configuração versionado.

### Entenda as extensões

- **CA:TRUE:** informa que o certificado pertence a uma autoridade certificadora.
- **pathlen:0:** impede que esta intermediária emita certificados para outra CA subordinada. Ela pode emitir certificados finais, como os de servidor e cliente.
- **keyCertSign:** permite que a chave da intermediária assine certificados.
- **cRLSign:** permite que a chave assine listas de certificados revogados.
- **Authority Key Identifier:** identifica a chave da autoridade que assinou o certificado; neste caso, a CA raiz.
- **Subject Key Identifier:** identifica a chave pública da própria intermediária.
- **CRL Distribution Points:** informa o endereço da lista de revogação publicada pela autoridade superior.

## 4. Configuração do OpenSSL

A configuração fica em `ca/intermediaria/openssl.cnf`.

A seção `[ dados_intermediaria ]` define a identidade da autoridade. A seção `[ v3_intermediate_req ]` define as extensões incluídas na solicitação de certificado (CSR). A seção `[ v3_intermediate_ca ]` define as extensões que a CA raiz aplica ao certificado final da intermediária.

Trecho principal:

```ini
[ req ]
prompt = no
distinguished_name = dados_intermediaria
default_md = sha384
req_extensions = v3_intermediate_req

[ dados_intermediaria ]
C = BR
ST = Mato Grosso
O = Clinica Aurora Lab
OU = Grupo 1 - Seguranca de Dados
CN = CA Intermediaria Clinica Aurora Lab

[ v3_intermediate_req ]
basicConstraints = critical, CA:TRUE, pathlen:0
keyUsage = critical, keyCertSign, cRLSign

[ v3_intermediate_ca ]
subjectKeyIdentifier = hash
authorityKeyIdentifier = keyid:always,issuer
basicConstraints = critical, CA:TRUE, pathlen:0
keyUsage = critical, keyCertSign, cRLSign
```

A seção de solicitação registra o pedido da intermediária. A seção de certificado final é aplicada quando a CA raiz assina esse pedido. A assinatura da CA raiz é o que estabelece a relação de confiança entre as duas autoridades.

## 5. Geração da chave privada da intermediária

O procedimento utilizado para gerar a chave EC P-384 protegida por senha é:

```bash
mkdir -p ca/intermediaria/private

openssl genpkey -algorithm EC \\
  -pkeyopt ec_paramgen_curve:secp384r1 \\
  -aes-256-cbc \\
  -out ca/intermediaria/private/intermediate-ca.key
```

Explicação:

- `genpkey`: gera uma chave privada.
- `-algorithm EC`: seleciona criptografia de curva elíptica.
- `ec_paramgen_curve:secp384r1`: seleciona a curva P-384.
- `-aes-256-cbc`: protege o arquivo da chave com senha usando AES-256-CBC.
- `-out`: define o caminho do arquivo gerado.

**Atenção:** a chave privada é material sensível e não deve ser adicionada ao Git. O comando acima registra o procedimento; não o execute novamente se a chave existente já estiver em uso, pois uma nova chave não corresponde ao certificado intermediário atualmente publicado.

## 6. Criação da solicitação de certificado (CSR)

A CSR contém a identidade e a chave pública da intermediária. Ela é assinada pela chave privada da própria intermediária, mas ainda não é um certificado confiável.

Comando utilizado no procedimento:

```bash
openssl req -new \\
  -key ca/intermediaria/private/intermediate-ca.key \\
  -config ca/intermediaria/openssl.cnf \\
  -out ca/intermediaria/intermediate-ca.csr
```

Parâmetros:

- `req -new`: cria uma nova solicitação de certificado.
- `-key`: utiliza a chave privada da intermediária.
- `-config`: carrega os dados de identificação e as extensões configuradas.
- `-out`: grava a solicitação em formato PEM.

Para inspecionar a CSR local:

```bash
openssl req -in ca/intermediaria/intermediate-ca.csr \\
  -noout -text -verify
```

A opção `-verify` verifica a assinatura da própria solicitação. A CSR é um arquivo temporário de trabalho e não precisa ser mantida no repositório.

## 7. Assinatura da CSR pela CA raiz

A CA raiz assina a solicitação e gera o certificado da CA intermediária:

```bash
openssl x509 -req \\
  -in ca/intermediaria/intermediate-ca.csr \\
  -CA ca/raiz/root-ca.crt \\
  -CAkey /c/CA-Offline-Grupo1/private/root-ca.key \\
  -CAcreateserial \\
  -out ca/intermediaria/intermediate-ca.crt \\
  -days 1825 \\
  -sha384 \\
  -extfile ca/intermediaria/openssl.cnf \\
  -extensions v3_intermediate_ca
```

Explicação dos parâmetros:

- `x509 -req`: emite um certificado a partir de uma CSR.
- `-in`: indica a CSR da intermediária.
- `-CA`: informa o certificado público da CA que assinará a solicitação.
- `-CAkey`: informa a chave privada da CA raiz, armazenada fora do repositório.
- `-CAcreateserial`: cria um arquivo local de número de série caso ainda não exista.
- `-out`: define o certificado intermediário de saída.
- `-days 1825`: define validade de cinco anos.
- `-sha384`: seleciona SHA-384 para a assinatura.
- `-extfile` e `-extensions`: aplicam as extensões da seção `v3_intermediate_ca`.

A senha da chave privada da CA raiz deve ser digitada diretamente no prompt do OpenSSL, quando solicitada. Não a coloque no comando nem no relatório.

## 8. Verificação do certificado e da cadeia

### 8.1. Conferir os dados do certificado

```bash
openssl x509 -in ca/intermediaria/intermediate-ca.crt \\
  -noout -subject -issuer -dates -serial
```

Dados confirmados no certificado publicado:

| Campo | Valor |
|---|---|
| Subject | CA Intermediaria Clinica Aurora Lab |
| Issuer | CA Raiz Clinica Aurora Lab |
| Not Before | 07/12/2026 06:16:11 UTC |
| Not After | 06/12/2031 06:16:11 UTC |
| Serial | 04DB068DD221C3063B549037F8EF036B2DA901EF |

O Subject identifica a CA intermediária. O Issuer identifica a CA raiz, mostrando que o certificado não é autoassinado.

### 8.2. Conferir algoritmo e extensões

```bash
openssl x509 -in ca/intermediaria/intermediate-ca.crt \\
  -noout -text
```

No resultado, conferir:

- Public Key Algorithm: id-ecPublicKey.
- Public-Key: 384 bit.
- ASN1 OID: secp384r1.
- Signature Algorithm: ecdsa-with-SHA384.
- Basic Constraints: critical, CA:TRUE, pathlen:0.
- Key Usage: critical, Certificate Sign, CRL Sign.

### 8.3. Validar a cadeia até a CA raiz

```bash
openssl verify \\
  -CAfile ca/raiz/root-ca.crt \\
  ca/intermediaria/intermediate-ca.crt
```

Resultado registrado anteriormente:

```text
ca/intermediaria/intermediate-ca.crt: OK
```

Esse resultado confirma que o certificado intermediário é validado pela CA raiz informada como âncora de confiança.

## 9. Relação com as etapas seguintes

A hierarquia do projeto fica organizada assim:

```text
CA Raiz Clínica Aurora
  ECDSA P-384 / SHA-384
  CA:TRUE, pathlen:1
        |
        | assina
        v
CA Intermediária Clínica Aurora
  ECDSA P-384 / SHA-384
  CA:TRUE, pathlen:0
        |
        | emite certificados finais
        +----------------------+
        |                      |
        v                      v
Certificado do servidor   Certificado do cliente
serverAuth                clientAuth
ECDSA P-256               ECDSA P-256
```

O certificado do servidor é utilizado pelo Nginx para estabelecer HTTPS. O certificado de cliente é utilizado para autenticação mútua TLS (mTLS) na área administrativa. As duas emissões são detalhadas na Etapa 03 e os testes de funcionamento estão na Etapa 05.

## 10. Proteção dos arquivos

Os seguintes arquivos devem permanecer fora do versionamento:

- `ca/intermediaria/private/intermediate-ca.key`;
- `ca/intermediaria/intermediate-ca.csr`;
- arquivos temporários de serial e backups do OpenSSL, quando gerados.

O certificado público `ca/intermediaria/intermediate-ca.crt` e a configuração `ca/intermediaria/openssl.cnf` podem ser versionados. A chave privada da CA raiz permanece no armazenamento offline definido na Etapa 02.

## 11. Conclusão

A CA intermediária da Clínica Aurora foi emitida pela CA raiz, utilizando chave pública EC da curva secp384r1 e assinatura ECDSA-SHA384. O certificado possui validade de cinco anos, está identificado como autoridade certificadora e utiliza `pathlen:0`, `keyCertSign` e `cRLSign`.

A verificação com OpenSSL retornou `OK` para a cadeia entre o certificado intermediário e a CA raiz. Essa intermediária passou a ser a autoridade utilizada nas etapas seguintes para emissão dos certificados finais de servidor e cliente.

**Observação sobre evidências:** os parâmetros, o número de série, a validade, as extensões e o emissor foram conferidos no certificado público atualmente versionado. O resultado `openssl verify` OK já havia sido observado durante a execução do projeto. Não foi anexada uma captura de tela histórica do terminal nesta etapa.

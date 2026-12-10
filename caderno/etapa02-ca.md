# Etapa 02 — Autoridade certificadora: raiz e intermediária

**Projeto:** Servidor Web Seguro — Clínica Aurora  
**Equipe:** Grupo 1 — Krystyan Douglas e Gabriel Siqueira  
**Data:** 01/12/2026

## A. CA raiz

### 1. Identificação

- Projeto: Servidor Web Seguro — Clínica Aurora
- Data registrada no certificado: 01/12/2026
- Autoridade certificadora: CA Raiz Clínica Aurora Lab
- Arquivo do certificado público: `ca/raiz/root-ca.crt`
- Arquivo da chave privada: `C:/CA-Offline-Grupo1/private/root-ca.key` (armazenado fora do repositório)

### 2. Objetivo

Criar uma Autoridade Certificadora (CA) raiz própria para estabelecer a confiança da infraestrutura de certificados da Clínica Aurora.

A CA raiz é a autoridade de confiança no topo da hierarquia. Ela assina o certificado da CA intermediária, que é utilizada nas etapas seguintes para emitir os certificados de servidor e cliente.

A chave privada da CA raiz deve permanecer protegida e offline. O repositório contém o certificado público e os arquivos operacionais não secretos da raiz; não contém sua chave privada.

### 3. Parâmetros utilizados

| Parâmetro | Configuração confirmada |
|---|---|
| Nome comum (CN) | CA Raiz Clinica Aurora Lab |
| País (C) | BR |
| Estado (ST) | Mato Grosso |
| Organização (O) | Clinica Aurora Lab |
| Unidade organizacional (OU) | Grupo 1 - Seguranca de Dados |
| Tipo de chave pública | EC (curva elíptica) |
| Curva | secp384r1 (384 bits) |
| Algoritmo de assinatura | ECDSA com SHA-384 |
| Validade do certificado | 3650 dias (10 anos) |
| Função | Autoridade certificadora |
| Basic Constraints | CA:TRUE, pathlen:1 |
| Key Usage | keyCertSign e cRLSign |

**O que esses parâmetros significam:**

- **ECDSA P-384 / secp384r1:** algoritmo e curva usados pela chave da CA. O certificado público confirma uma chave EC de 384 bits.
- **SHA-384:** função hash utilizada no algoritmo de assinatura do certificado.
- **CA:TRUE:** identifica o certificado como pertencente a uma autoridade certificadora.
- **pathlen:1:** permite uma única camada de CA subordinada abaixo da raiz. Neste projeto, essa camada é a CA intermediária.
- **keyCertSign:** permite utilizar a chave para assinar certificados.
- **cRLSign:** permite utilizar a chave para assinar listas de certificados revogados (CRLs).

### 4. Configuração do OpenSSL

As informações da CA raiz estão definidas em:

`ca/raiz/openssl.cnf`

A seção `[ dados_ca ]` define os dados de identificação. A seção `[ v3_ca ]` define as extensões de autoridade certificadora:

```ini
[ req ]
prompt = no
distinguished_name = dados_ca
x509_extensions = v3_ca
default_md = sha384

[ dados_ca ]
C = BR
ST = Mato Grosso
O = Clinica Aurora Lab
OU = Grupo 1 - Seguranca de Dados
CN = CA Raiz Clinica Aurora Lab

[ v3_ca ]
subjectKeyIdentifier = hash
authorityKeyIdentifier = keyid:always,issuer
basicConstraints = critical, CA:true, pathlen:1
keyUsage = critical, keyCertSign, cRLSign
```

- `prompt = no`: utiliza os dados do arquivo de configuração sem perguntar cada campo no terminal.
- `distinguished_name`: indica a seção com os dados de identificação.
- `x509_extensions`: indica as extensões do certificado autoassinado.
- `default_md = sha384`: define SHA-384 como algoritmo de hash para a assinatura.

### 5. Geração da chave e do certificado

A chave privada foi mantida fora do repositório, no armazenamento separado da CA raiz. O caminho utilizado pela configuração é:

`C:/CA-Offline-Grupo1/private/root-ca.key`

Geramos a chave EC P-384 protegida por senha:

```bash
openssl genpkey -algorithm EC \
  -pkeyopt ec_paramgen_curve:secp384r1 \
  -aes-256-cbc \
  -out /c/CA-Offline-Grupo1/private/root-ca.key
```

Esse comando cria uma chave privada usando a curva secp384r1 e protege o arquivo com senha por AES-256-CBC. **Não execute novamente se a chave já existir:** gerar outra chave não substitui a chave original de forma segura e pode quebrar a relação com o certificado já emitido.

O certificado raiz é autoassinado, ou seja, a própria chave privada correspondente assina o certificado:

```bash
openssl req -x509 -new \
  -key /c/CA-Offline-Grupo1/private/root-ca.key \
  -sha384 \
  -days 3650 \
  -config ca/raiz/openssl.cnf \
  -extensions v3_ca \
  -out ca/raiz/root-ca.crt
```

Mantemos a chave privada no armazenamento local protegido, sem regenerá-la enquanto o certificado correspondente estiver em uso.

### 6. Verificação do certificado

#### 6.1. Conferir identificação, validade e número de série

```bash
openssl x509 -in ca/raiz/root-ca.crt \
  -noout -subject -issuer -dates -serial
```

O que o comando faz:

- `-in`: informa o certificado que será lido.
- `-noout`: evita imprimir o certificado inteiro em Base64.
- `-subject`: mostra a identificação do titular.
- `-issuer`: mostra quem assinou o certificado.
- `-dates`: mostra o início e o fim da validade.
- `-serial`: mostra o número de série.

**Dados confirmados no certificado publicado:**

| Campo | Valor |
|---|---|
| Subject | CA Raiz Clinica Aurora Lab |
| Issuer | CA Raiz Clinica Aurora Lab |
| Not Before | 01/12/2026 |
| Not After | 28/11/2036 |
| Serial | 227E2805AEDBCB67577C4160EA641E9ACF8B3B2F |

O Subject e o Issuer são iguais porque o certificado da CA raiz é autoassinado.

#### 6.2. Conferir extensões e algoritmo

```bash
openssl x509 -in ca/raiz/root-ca.crt -noout -text
```

No resultado, verificar:

- Public Key Algorithm: id-ecPublicKey.
- Public-Key: 384 bit.
- Signature Algorithm: ecdsa-with-SHA384.
- Basic Constraints: critical, CA:TRUE, pathlen:1.
- Key Usage: critical, Certificate Sign, CRL Sign.

#### 6.3. Verificar o certificado autoassinado

```bash
openssl verify \
  -CAfile ca/raiz/root-ca.crt \
  ca/raiz/root-ca.crt
```

**Resultado da validação:**

```text
ca/raiz/root-ca.crt: OK
```

Esse teste confirma que o certificado raiz é aceito quando ele próprio é informado como âncora de confiança. Ele não substitui a verificação posterior da cadeia completa do servidor e do cliente.

### 7. Resultado e relação com a CA intermediária

Nosso certificado público confirma os parâmetros descritos nesta etapa:

- A CA raiz possui chave pública EC de 384 bits.
- A assinatura do certificado utiliza ECDSA com SHA-384.
- O certificado é autoassinado.
- A autoridade está identificada como CA e possui as permissões de assinatura de certificados e CRLs.
- O limite `pathlen:1` reserva uma camada subordinada para a CA intermediária do projeto.

A CA intermediária é subordinada à raiz e utiliza `pathlen:0`, o que impede a validação de uma cadeia com outra CA intermediária não autoemitida abaixo dela. Essa hierarquia é utilizada nas etapas de emissão dos certificados de servidor e cliente.

### 8. Proteção da chave privada

Mantemos a chave privada da CA raiz fora do GitHub, no caminho de armazenamento externo. O certificado público `root-ca.crt`, a configuração e os registros não secretos da CA são versionados.

Não adicionar ao repositório:

- `root-ca.key`;
- cópias ou backups da chave privada;
- arquivos PKCS#12 que contenham a chave privada;
- senhas usadas para proteger a chave.

A chave raiz não deve ser copiada para o contêiner Nginx nem utilizada na rotina normal de execução do servidor. O Nginx precisa dos certificados públicos e da chave privada do servidor, não da chave privada da CA raiz.

### 9. Conclusão

A CA raiz da Clínica Aurora foi criada com uma chave EC da curva secp384r1 e certificado assinado com ECDSA-SHA384. O certificado público registra validade de dez anos, identifica a autoridade como CA e define `pathlen:1`, permitindo a hierarquia planejada com uma CA intermediária.

A verificação do próprio certificado confirma a correspondência entre Subject e Issuer e permite validar a raiz como âncora de confiança. A chave privada permanece em armazenamento externo, separada do repositório.



## B. CA intermediária

### 1. Identificação

- Projeto: Servidor Web Seguro — Clínica Aurora
- Autoridade certificadora: CA Intermediária Clínica Aurora Lab
- Certificado público: `ca/intermediaria/intermediate-ca.crt`
- Configuração: `ca/intermediaria/openssl.cnf`
- Chave privada: `ca/intermediaria/private/intermediate-ca.key` (arquivo local, fora do versionamento)

### 2. Objetivo

Criar uma Autoridade Certificadora (CA) intermediária subordinada à CA raiz da Clínica Aurora.

A CA intermediária funciona como uma autoridade de emissão abaixo da raiz. A CA raiz assina o certificado da intermediária; depois, a intermediária emite os certificados finais do servidor e do cliente.

Essa separação evita o uso rotineiro da chave privada da CA raiz. A chave raiz permanece em armazenamento externo/offline, enquanto a chave da intermediária é utilizada nos procedimentos de emissão definidos pelo projeto.

### 3. Parâmetros confirmados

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

#### Entenda as extensões

- **CA:TRUE:** informa que o certificado pertence a uma autoridade certificadora.
- **pathlen:0:** impede que uma cadeia válida contenha outra CA intermediária não autoemitida abaixo desta. Não impede matematicamente a assinatura de um certificado de CA.
- **keyCertSign:** permite que a chave da intermediária assine certificados.
- **cRLSign:** permite que a chave assine listas de certificados revogados.
- **Authority Key Identifier:** identifica a chave da autoridade que assinou o certificado; neste caso, a CA raiz.
- **Subject Key Identifier:** identifica a chave pública da própria intermediária.
- **CRL Distribution Points:** informa o endereço da lista de revogação publicada pela autoridade superior.

### 4. Configuração do OpenSSL

A configuração fica em `ca/intermediaria/openssl.cnf`.

A seção `[ dados_intermediaria ]` define a identidade da autoridade. A seção `[ v3_intermediate_req ]` define as extensões incluídas na solicitação de certificado (CSR). A configuração da CSR está na intermediária; as extensões efetivas da emissão são definidas pela seção `[ v3_intermediate_ca ]` de `ca/raiz/openssl.cnf`.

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

A seção de solicitação registra o pedido da intermediária. A seção `[ v3_intermediate_ca ]` no arquivo da raiz também inclui `crlDistributionPoints`, necessário para reproduzir o certificado vigente. A raiz usa `copy_extensions = none` e define as extensões finais. A assinatura da CA raiz é o que estabelece a relação de confiança entre as duas autoridades.

### 5. Geração da chave privada da intermediária

Geramos a chave EC P-384 da intermediária, protegida por senha:

```bash
mkdir -p ca/intermediaria/private

openssl genpkey -algorithm EC \
  -pkeyopt ec_paramgen_curve:secp384r1 \
  -aes-256-cbc \
  -out ca/intermediaria/private/intermediate-ca.key
```

Explicação:

- `genpkey`: gera uma chave privada.
- `-algorithm EC`: seleciona criptografia de curva elíptica.
- `ec_paramgen_curve:secp384r1`: seleciona a curva P-384.
- `-aes-256-cbc`: protege o arquivo da chave com senha usando AES-256-CBC.
- `-out`: define o caminho do arquivo gerado.

A chave privada é material sensível e permanece fora do Git. A geração é realizada somente quando uma nova identidade criptográfica é necessária, pois uma nova chave não corresponde ao certificado em uso.

### 6. Criação da solicitação de certificado (CSR)

A CSR contém a identidade e a chave pública da intermediária. Ela é assinada pela chave privada da própria intermediária, mas ainda não é um certificado confiável.

Criação da solicitação de assinatura (CSR):

```bash
openssl req -new \
  -key ca/intermediaria/private/intermediate-ca.key \
  -config ca/intermediaria/openssl.cnf \
  -out ca/intermediaria/intermediate-ca.csr
```

Parâmetros:

- `req -new`: cria uma nova solicitação de certificado.
- `-key`: utiliza a chave privada da intermediária.
- `-config`: carrega os dados de identificação e as extensões configuradas.
- `-out`: grava a solicitação em formato PEM.

Para inspecionar a CSR local:

```bash
openssl req -in ca/intermediaria/intermediate-ca.csr \
  -noout -text -verify
```

A opção `-verify` verifica a assinatura da própria solicitação. A CSR é um arquivo temporário de trabalho e não precisa ser mantida no repositório.

### 7. Assinatura da CSR pela CA raiz

O certificado da intermediária inclui o ponto de distribuição da CRL da raiz e seu número de série consta no banco `ca/raiz/database/index.txt`.

Assinatura da CSR com `openssl x509 -req`:

```bash
openssl x509 -req \
  -in ca/intermediaria/intermediate-ca.csr \
  -CA ca/raiz/root-ca.crt \
  -CAkey /c/CA-Offline-Grupo1/private/root-ca.key \
  -CAcreateserial \
  -out ca/intermediaria/intermediate-ca.crt \
  -days 1825 \
  -sha384 \
  -extfile ca/intermediaria/openssl.cnf \
  -extensions v3_intermediate_ca
```

O comando `openssl x509 -req` assina a CSR, mas não registra automaticamente a emissão no banco da raiz. A seção indicada em `ca/intermediaria/openssl.cnf` também não inclui o ponto de distribuição da CRL. Para emitir um certificado com todas as extensões da intermediária em uso e registrar seu número de série, o procedimento utiliza `openssl ca` com a configuração da raiz. A emissão de novos certificados é realizada somente quando necessária, sem substituir os certificados em uso.

Procedimento de emissão com registro no banco da CA raiz:

```bash
openssl ca -config ca/raiz/openssl.cnf \
  -extensions v3_intermediate_ca -days 1825 -md sha384 \
  -in ca/intermediaria/intermediate-ca.csr \
  -out ca/intermediaria/intermediate-ca.crt -notext
```

A seção da raiz contém:

```ini
[ v3_intermediate_ca ]
subjectKeyIdentifier = hash
authorityKeyIdentifier = keyid:always,issuer
basicConstraints = critical, CA:true, pathlen:0
keyUsage = critical, keyCertSign, cRLSign
crlDistributionPoints = URI:http://portal.clinica-aurora.lab/crl/root-ca.crl
```

`openssl ca` utiliza o banco e o serial configurados, registrando a emissão. A senha deve ser digitada no prompt e não incluída no caderno. Os bancos existentes devem ser preservados.

### 8. Verificação do certificado e da cadeia

#### 8.1. Conferir os dados do certificado

```bash
openssl x509 -in ca/intermediaria/intermediate-ca.crt \
  -noout -subject -issuer -dates -serial
```

Dados confirmados no certificado publicado:

| Campo | Valor |
|---|---|
| Subject | CA Intermediaria Clinica Aurora Lab |
| Issuer | CA Raiz Clinica Aurora Lab |
| Not Before | 07/12/2026 |
| Not After | 06/12/2031 |
| Serial | 04DB068DD221C3063B549037F8EF036B2DA901EF |

O Subject identifica a CA intermediária. O Issuer identifica a CA raiz, mostrando que o certificado não é autoassinado.

#### 8.2. Conferir algoritmo e extensões

```bash
openssl x509 -in ca/intermediaria/intermediate-ca.crt \
  -noout -text
```

No resultado, conferir:

- Public Key Algorithm: id-ecPublicKey.
- Public-Key: 384 bit.
- ASN1 OID: secp384r1.
- Signature Algorithm: ecdsa-with-SHA384.
- Basic Constraints: critical, CA:TRUE, pathlen:0.
- Key Usage: critical, Certificate Sign, CRL Sign.

#### 8.3. Validar a cadeia até a CA raiz

```bash
openssl verify \
  -CAfile ca/raiz/root-ca.crt \
  ca/intermediaria/intermediate-ca.crt
```

Resultado registrado:

```text
ca/intermediaria/intermediate-ca.crt: OK
```

Esse resultado confirma que o certificado intermediário é validado pela CA raiz informada como âncora de confiança.

### 9. Banco de dados da CA intermediária

Inicialização dos arquivos de controle, aplicável **exclusivamente a uma CA nova**, sem banco, serial ou CRL existentes:

```bash
mkdir -p ca/intermediaria/database/newcerts
touch ca/intermediaria/database/index.txt
printf 'F\n' > ca/intermediaria/database/serial
printf '01\n' > ca/intermediaria/database/crlnumber
```

Os redirecionamentos sobrescrevem os arquivos de controle. Não executar em uma CA já utilizada. O banco vigente deve ser preservado.

### 10. Relação com as etapas seguintes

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

### 11. Proteção dos arquivos

Os seguintes arquivos devem permanecer fora do versionamento:

- `ca/intermediaria/private/intermediate-ca.key`;
- `ca/intermediaria/intermediate-ca.csr`;
- arquivos temporários de serial e backups do OpenSSL, quando gerados.

O certificado público `ca/intermediaria/intermediate-ca.crt` e a configuração `ca/intermediaria/openssl.cnf` podem ser versionados. A chave privada da CA raiz permanece no armazenamento offline definido na Etapa 02.

### 12. Conclusão

A CA intermediária da Clínica Aurora foi emitida pela CA raiz, utilizando chave pública EC da curva secp384r1 e assinatura ECDSA-SHA384. O certificado possui validade de cinco anos, está identificado como autoridade certificadora e utiliza `pathlen:0`, `keyCertSign` e `cRLSign`.

A verificação com OpenSSL retornou `OK` para a cadeia entre o certificado intermediário e a CA raiz. Essa intermediária passou a ser a autoridade utilizada nas etapas seguintes para emissão dos certificados finais de servidor e cliente.



## C. Evidências

- `ca/raiz/root-ca.crt`: certificado autoassinado, identidade, validade e extensões da raiz.
- `ca/intermediaria/intermediate-ca.crt`: certificado da intermediária, emissor e restrições de CA.
- `ca/raiz/database/index.txt`: registro de emissão da intermediária.
- `ca/raiz/openssl.cnf` e `ca/intermediaria/openssl.cnf`: parâmetros da infraestrutura.

As chaves privadas não integram os materiais de evidência. A confirmação da proteção por senha deve ser realizada localmente sem exibir as chaves.
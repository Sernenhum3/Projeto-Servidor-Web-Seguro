# Etapa 02 — Criação da CA raiz

## 1. Identificação

- Projeto: Servidor Web Seguro — Clínica Aurora
- Grupo: 1
- Data registrada no certificado: 01/12/2026
- Autoridade certificadora: CA Raiz Clínica Aurora Lab
- Arquivo do certificado público: `ca/raiz/root-ca.crt`
- Arquivo da chave privada: `C:/CA-Offline-Grupo1/private/root-ca.key` (armazenado fora do repositório)

A data acima foi obtida do campo de início de validade do certificado. Ela não representa necessariamente o horário exato em que os comandos foram executados.

## 2. Objetivo

Criar uma Autoridade Certificadora (CA) raiz própria para estabelecer a confiança da infraestrutura de certificados da Clínica Aurora.

A CA raiz é a autoridade de confiança no topo da hierarquia. Ela assina o certificado da CA intermediária, que é utilizada nas etapas seguintes para emitir os certificados de servidor e cliente.

A chave privada da CA raiz deve permanecer protegida e offline. O repositório contém somente o certificado público da raiz.

## 3. Parâmetros utilizados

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

## 4. Configuração do OpenSSL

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

## 5. Geração da chave e do certificado

A chave privada foi mantida fora do repositório, no armazenamento separado da CA raiz. O caminho utilizado pela configuração é:

`C:/CA-Offline-Grupo1/private/root-ca.key`

O comando de geração de uma chave EC P-384 é:

```bash
openssl genpkey -algorithm EC \\
  -pkeyopt ec_paramgen_curve:secp384r1 \\
  -aes-256-cbc \\
  -out /c/CA-Offline-Grupo1/private/root-ca.key
```

Esse comando cria uma chave privada usando a curva secp384r1 e protege o arquivo com senha por AES-256-CBC. **Não execute novamente se a chave já existir:** gerar outra chave não substitui a chave original de forma segura e pode quebrar a relação com o certificado já emitido.

O certificado raiz é autoassinado, ou seja, a própria chave privada correspondente assina o certificado:

```bash
openssl req -x509 -new \\
  -key /c/CA-Offline-Grupo1/private/root-ca.key \\
  -sha384 \\
  -days 3650 \\
  -config ca/raiz/openssl.cnf \\
  -extensions v3_ca \\
  -out ca/raiz/root-ca.crt
```

**Atenção:** os comandos acima descrevem o procedimento de geração compatível com o certificado e com a configuração versionados. A chave privada não foi publicada, portanto sua forma de proteção deve ser conferida somente no arquivo local original. Não gere uma nova chave para tentar reproduzir a evidência.

## 6. Verificação do certificado

### 6.1. Conferir identificação, validade e número de série

```bash
openssl x509 -in ca/raiz/root-ca.crt \\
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
| Not Before | 01/12/2026 02:15:21 UTC |
| Not After | 28/11/2036 02:15:21 UTC |
| Serial | 227E2805AEDBCB67577C4160EA641E9ACF8B3B2F |

O Subject e o Issuer são iguais porque o certificado da CA raiz é autoassinado.

### 6.2. Conferir extensões e algoritmo

```bash
openssl x509 -in ca/raiz/root-ca.crt -noout -text
```

No resultado, verificar:

- Public Key Algorithm: id-ecPublicKey.
- Public-Key: 384 bit.
- Signature Algorithm: ecdsa-with-SHA384.
- Basic Constraints: critical, CA:TRUE, pathlen:1.
- Key Usage: critical, Certificate Sign, CRL Sign.

### 6.3. Verificar o certificado autoassinado

```bash
openssl verify \\
  -CAfile ca/raiz/root-ca.crt \\
  ca/raiz/root-ca.crt
```

Resultado esperado:

```text
ca/raiz/root-ca.crt: OK
```

Esse teste confirma que o certificado raiz é aceito quando ele próprio é informado como âncora de confiança. Ele não substitui a verificação posterior da cadeia completa do servidor e do cliente.

## 7. Resultado e relação com a CA intermediária

O certificado público encontrado no repositório confirma os parâmetros descritos nesta etapa:

- A CA raiz possui chave pública EC de 384 bits.
- A assinatura do certificado utiliza ECDSA com SHA-384.
- O certificado é autoassinado.
- A autoridade está identificada como CA e possui as permissões de assinatura de certificados e CRLs.
- O limite `pathlen:1` reserva uma camada subordinada para a CA intermediária do projeto.

A CA intermediária é subordinada à raiz e utiliza `pathlen:0`, o que impede a criação de outra CA subordinada abaixo dela. Essa hierarquia é utilizada nas etapas de emissão dos certificados de servidor e cliente.

## 8. Proteção da chave privada

A chave privada da CA raiz fica fora do GitHub, no caminho externo configurado para a equipe. Somente o certificado público `root-ca.crt` é versionado.

Não adicionar ao repositório:

- `root-ca.key`;
- cópias ou backups da chave privada;
- arquivos PKCS#12 que contenham a chave privada;
- senhas usadas para proteger a chave.

A chave raiz não deve ser copiada para o contêiner Nginx nem utilizada na rotina normal de execução do servidor. O Nginx precisa dos certificados públicos e da chave privada do servidor, não da chave privada da CA raiz.

## 9. Conclusão

A CA raiz da Clínica Aurora foi criada com uma chave EC da curva secp384r1 e certificado assinado com ECDSA-SHA384. O certificado público registra validade de dez anos, identifica a autoridade como CA e define `pathlen:1`, permitindo a hierarquia planejada com uma CA intermediária.

A verificação do próprio certificado confirma a correspondência entre Subject e Issuer e permite validar a raiz como âncora de confiança. A chave privada permanece em armazenamento externo, separada do repositório.

**Observação sobre evidências:** os parâmetros técnicos e os dados de validade foram conferidos no certificado público atualmente versionado. Uma captura de tela do terminal ou do certificado não foi anexada nesta etapa; caso o professor exija imagem como evidência, ela deve ser obtida no ambiente local e adicionada ao caderno, sem mostrar a chave privada nem sua senha.

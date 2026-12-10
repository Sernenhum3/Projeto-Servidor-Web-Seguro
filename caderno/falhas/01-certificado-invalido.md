# Falha 01 — Certificado inválido

**Grupo:** 01 — Clínica Aurora  
**Integrantes:** Krystyan Douglas e Gabriel Siqueira  
**Data:** 07/12/2026

## 1. Hipótese

Avaliamos a validação da identidade e do período de validade de certificados TLS. Nossa hipótese é que um certificado expirado ou cujo SAN não corresponda ao domínio acessado seja rejeitado, mesmo quando a assinatura da autoridade certificadora for válida.

## 2. Ambiente e execução

Utilizamos OpenSSL e curl no ambiente isolado da Clínica Aurora. Separamos dois certificados públicos experimentais: [`server-san-errado.crt`](server-san-errado.crt), com nomes alternativos incompatíveis com o domínio principal, e [`server-expirado.crt`](server-expirado.crt), com validade de 01/01/2025 a 02/01/2025. Mantivemos o certificado estável inalterado.

O arquivo [`server-san-errado.ext`](server-san-errado.ext) define as extensões do cenário de SAN incorreto. Os nomes experimentais são `portal-errado.clinica-aurora.lab` e `www-errado.clinica-aurora.lab`.

## 3. Comandos de verificação e reprodução

Executamos as verificações de validade e identidade com a cadeia de confiança do laboratório. A inspeção dos certificados e a reprodução da validação local podem ser feitas com os comandos abaixo, a partir da raiz do repositório:

```bash
DIR="caderno/falhas"
openssl x509 -in "$DIR/server-san-errado.crt" -noout -subject -issuer -dates -ext subjectAltName
openssl x509 -in "$DIR/server-expirado.crt" -noout -subject -issuer -dates

openssl verify -CAfile ca/raiz/root-ca.crt \
  -untrusted ca/intermediaria/intermediate-ca.crt \
  -verify_hostname portal.clinica-aurora.lab "$DIR/server-san-errado.crt"
openssl verify -CAfile ca/raiz/root-ca.crt \
  -untrusted ca/intermediaria/intermediate-ca.crt \
  -verify_hostname portal-errado.clinica-aurora.lab "$DIR/server-san-errado.crt"
openssl verify -CAfile ca/raiz/root-ca.crt \
  -untrusted ca/intermediaria/intermediate-ca.crt "$DIR/server-expirado.crt"
```

A verificação em rede depende da instalação do certificado experimental e da chave correspondente em uma instância isolada. Com o endereço e a porta locais dessa instância configurados, a reprodução dos testes com `s_client` deve incluir `-verify_hostname` e `-verify_return_error`; no curl, deve-se fornecer a CA confiável e acessar o hostname a ser validado. Não utilizamos a desativação da verificação de identidade como correção.

## 4. Evidências e resultados

| Cenário | Ferramenta | Resultado observado |
|---|---|---|
| SAN incorreto, domínio principal | OpenSSL | Erro 62 — `hostname mismatch` |
| SAN incorreto, nome experimental correspondente | OpenSSL | `OK` |
| Certificado expirado | OpenSSL | Erro 10 — `certificate has expired` |
| SAN incorreto, domínio principal | OpenSSL s_client | `verify error num=62` |
| SAN correspondente | OpenSSL s_client | `CONNECTION ESTABLISHED`, TLS 1.3, `Verification: OK` |
| SAN incorreto, domínio principal | curl/Schannel | curl 60 |
| SAN correspondente | curl | HTTP 200 OK |

A saída da validação do certificado expirado apresentou:

```text
error 10 at 0 depth lookup: certificate has expired
verification failed
```

O certificado com SAN incorreto foi aceito somente para o nome correspondente à identidade experimental. O navegador deve aplicar a mesma verificação de identidade e validade, mas não registramos nesta etapa uma evidência de execução no navegador nem uma saída de curl ou s_client para o cenário expirado.

## 5. Correção e reteste

Mantivemos o certificado estável `servidor/certificados/server.crt`, com os SANs definidos na Ficha 01 e validade vigente. O procedimento de verificação é:

```bash
openssl verify -CAfile ca/raiz/root-ca.crt \
  -untrusted ca/intermediaria/intermediate-ca.crt \
  -verify_hostname portal.clinica-aurora.lab servidor/certificados/server.crt
```

Resultado registrado: `OK`. A cadeia e a identidade do servidor foram aceitas pelo OpenSSL.

## 6. Conclusão

Confirmamos a hipótese nas ferramentas testadas. Uma assinatura válida não substitui a verificação do SAN nem do intervalo de validade. A correção consiste em utilizar um certificado vigente, com identidade correspondente ao endereço acessado e cadeia confiável.
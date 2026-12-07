# Falha 01 — Certificado inválido

## 1. Hipótese

Um certificado de servidor expirado ou com SAN diferente
do domínio acessado deve ser rejeitado durante a validação.

## 2. Cenários

- Cenário A: certificado com SAN incorreto.
- Cenário B: certificado com período de validade expirado.

## 3. Resultado esperado

A validação deve identificar o problema e impedir
que o certificado seja considerado confiável.

## 4. Evidências

A preencher após os testes.

## 5. Correção

A preencher após os testes.

## 6. Reteste

A preencher após os testes.

### Cenário A — SAN incorreto

**Certificado utilizado:** server-san-errado.crt

**Teste com o domínio verdadeiro:**

Resultado: `error 62 — hostname mismatch`.

Conclusão: certificado rejeitado porque o SAN não corresponde ao domínio.

**Teste com o domínio presente no SAN:**

Resultado: `server-san-errado.crt: OK`.

Conclusão: certificado aceito para o nome que consta no SAN.

**Resultado do cenário:** falha reproduzida com sucesso.


### Cenário B — certificado expirado

Certificado utilizado: server-expirado.crt

Resultado:
error 10 at 0 depth lookup: certificate has expired
verification failed

Conclusão: certificado rejeitado por estar fora do período de validade.

## 5. Correção

Os certificados inválidos foram utilizados somente nos testes.
A correção consiste em emitir um novo certificado com SAN
correto e período de validade vigente.

O certificado original do servidor não foi alterado.

## 6. Reteste

Certificado utilizado: servidor/certificados/server.crt

Resultado: OK.

Conclusão: o certificado válido foi aceito pela verificação
da cadeia de confiança e do hostname.

### Evidência complementar — OpenSSL s_client

Teste com portal.clinica-aurora.lab:

Resultado: verify error num=62 — hostname mismatch.
A conexão TLS foi rejeitada pela validação do certificado.

Teste com portal-errado.clinica-aurora.lab:

Resultado: CONNECTION ESTABLISHED.
Protocolo: TLS 1.3.
Verification: OK.

Conclusão: o certificado foi aceito somente quando o hostname
correspondeu a um dos nomes presentes no SAN.

### Evidência complementar — curl

Teste com portal.clinica-aurora.lab:

Resultado: erro curl 60.
O Schannel identificou incompatibilidade de hostname.

Teste com portal-errado.clinica-aurora.lab:

Resultado: HTTP 200 OK.
O hostname foi validado e a conexão TLS foi estabelecida.

Conclusão: o curl confirmou a rejeição do SAN incorreto
e a aceitação do nome presente no certificado.

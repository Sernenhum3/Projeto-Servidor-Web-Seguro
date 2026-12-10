# Falha 01 — Certificado inválido

## 1. Hipótese

Um certificado de servidor expirado ou com SAN diferente do domínio acessado deve ser rejeitado durante a validação.

## 2. Execução

Foram preparados dois cenários experimentais:

- Cenário A: certificado com SAN incorreto.
- Cenário B: certificado com período de validade expirado.

Foram utilizados OpenSSL e curl para verificar a validade do certificado e a correspondência do hostname.

## 3. Evidências e resultados

### Cenário A — SAN incorreto

Certificado utilizado: server-san-errado.crt

Teste com o domínio verdadeiro:

Resultado: error 62 — hostname mismatch.

Conclusão: certificado rejeitado porque o SAN não corresponde ao domínio acessado.

Teste com o domínio presente no SAN:

Resultado: server-san-errado.crt: OK.

Conclusão: certificado aceito para o nome presente no SAN.

### Cenário B — certificado expirado

Certificado utilizado: server-expirado.crt

Resultado:

```text
error 10 at 0 depth lookup: certificate has expired
verification failed
```

Conclusão: certificado rejeitado por estar fora do período de validade.

### Evidência complementar — OpenSSL s_client

Teste com portal.clinica-aurora.lab:

Resultado: verify error num=62 — hostname mismatch.

Teste com portal-errado.clinica-aurora.lab:

Resultado: CONNECTION ESTABLISHED.
Protocolo: TLS 1.3.
Verification: OK.

Conclusão: o certificado foi validado somente quando o hostname correspondeu a um nome presente no SAN.

### Evidência complementar — curl

Teste com portal.clinica-aurora.lab:

Resultado: erro curl 60.
O Schannel identificou incompatibilidade de hostname.

Teste com portal-errado.clinica-aurora.lab:

Resultado: HTTP 200 OK.
O hostname foi validado e a conexão TLS foi estabelecida.

Conclusão: o curl confirmou a rejeição do SAN incorreto e a aceitação do nome presente no certificado.

## 4. Correção

Os certificados inválidos foram utilizados somente nos testes experimentais.

A correção consiste em emitir um novo certificado com SAN correto e período de validade vigente.

O certificado original do servidor não foi alterado.

## 5. Reteste

Certificado utilizado: servidor/certificados/server.crt

Resultado: OK.

Conclusão: o certificado válido foi aceito pela verificação da cadeia de confiança e do hostname.

## 6. Conclusão geral

Os testes demonstraram que certificados com SAN incorreto ou período de validade expirado são identificados durante a validação.

Após a correção, o certificado válido do servidor foi aceito pelo OpenSSL.
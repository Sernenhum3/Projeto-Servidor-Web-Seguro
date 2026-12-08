# Falha 03 — Certificado de cliente revogado

## 1. Hipótese

Um certificado de cliente revogado deve ser rejeitado pela validação da CRL, impedindo o acesso administrativo.

## 2. Execução

Inicialmente, foi utilizado o certificado:

cliente-teste.clinica-aurora.lab

A validação inicial da cadeia e da CRL apresentou:

```text
client.crt: OK
```

Em seguida, o certificado foi revogado pela CA intermediária do ambiente experimental.

Foi gerada uma nova CRL e ela foi utilizada pelo Nginx experimental.

## 3. Evidências e resultados

### Validação com OpenSSL

Resultado do certificado antigo:

```text
error 23 at 0 depth lookup: certificate revoked
```

Conclusão: o OpenSSL identificou a revogação do certificado.

### Teste de acesso administrativo

Foram realizados testes no Nginx experimental com a CRL atualizada.

Resultados:

- Sem certificado de cliente: HTTP 403 Forbidden.
- Com certificado revogado: HTTP 400 The SSL certificate error.

Conclusão: o Nginx rejeitou o certificado revogado.

### Medição temporal

Os horários registrados foram:

- Revogação: 22:30:54 UTC.
- Geração da CRL: 22:31:11 UTC.
- Nginx experimental iniciado: 22:52:26 UTC.
- Rejeição observada: 22:54:15 UTC.

A primeira rejeição registrada ocorreu 23 minutos e 21 segundos após a revogação.

Esse intervalo corresponde à observação experimental, não ao instante exato da propagação da revogação.

## 4. Correção

Após a revogação, foi gerada uma CRL atualizada, contendo a informação do certificado revogado.

O Nginx experimental foi configurado para utilizar a CRL atualizada.

Também foi emitido um novo certificado de cliente pela CA intermediária, utilizando uma nova chave privada.

## 5. Reteste

### Verificação com OpenSSL

Resultados:

- Certificado antigo: rejeitado por revogação (erro 23).
- Certificado renovado: válido (OK).

### Teste no Nginx experimental

O certificado renovado foi enviado durante a conexão TLS.

Resultados:

- Verificação do servidor: verify return:1.
- Acesso a /admin/: HTTP 200 OK.
- Mensagem retornada: Acesso administrativo autorizado.

Conclusão: o certificado renovado foi aceito e conseguiu acessar a área administrativa.

## 6. Conclusão geral

O experimento demonstrou que a revogação de um certificado de cliente é identificada pela CRL e impede o acesso administrativo.

Após a atualização da CRL, o certificado revogado continuou rejeitado, enquanto um novo certificado válido foi aceito.

Os testes confirmaram o funcionamento da revogação e da renovação de certificados no ambiente experimental.
# Falha 03 — Certificado de cliente revogado

## 1. Hipótese

Um certificado de cliente revogado deve ser rejeitado
pela validação da CRL, impedindo o acesso administrativo.

## 2. Condição inicial

Certificado: cliente-teste.clinica-aurora.lab

Resultado da validação da cadeia e da CRL:
client.crt: OK

## 3. Execução

A revogação será realizada na CA intermediária
do ambiente experimental.

## 4. Resultado esperado

O certificado revogado deve ser rejeitado
pela validação da CRL e pelo acesso administrativo.

## 5. Correção e reteste

Utilizar um novo certificado válido e confirmar
que o acesso autorizado volta a funcionar.

## 6. Evidências

Registrar a revogação, a geração da nova CRL,
a rejeição do certificado e o intervalo de detecção.

## 7. Teste de acesso administrativo

Foi utilizado um Nginx experimental com a CRL atualizada.

Resultados:

- Sem certificado de cliente: HTTP 403 Forbidden.
- Com certificado revogado: HTTP 400 The SSL certificate error.

Conclusão: o Nginx rejeitou o certificado revogado.

## 8. Medição temporal

- Revogação: 22:30:54 UTC.
- Geração da CRL: 22:31:11 UTC.
- Nginx experimental iniciado: 22:52:26 UTC.
- Rejeição observada: 22:54:15 UTC.

A primeira rejeição registrada ocorreu 23 minutos
e 21 segundos após a revogação.

Esse intervalo corresponde à observação experimental,
não ao instante exato da propagação da revogação.

## 9. Reteste com certificado renovado

Foi emitido um novo certificado de cliente pela CA intermediária,
utilizando uma nova chave privada.

Validação com OpenSSL:
- Certificado antigo: rejeitado por revogação (erro 23).
- Certificado renovado: válido (OK).

Teste no Nginx experimental:
- Certificado renovado enviado durante a conexão TLS.
- Verificação do servidor: verify return:1.
- Acesso a /admin/: HTTP 200 OK.
- Mensagem retornada: Acesso administrativo autorizado.

O resultado confirma que a revogação do certificado antigo
não impede o acesso de um cliente com certificado válido.
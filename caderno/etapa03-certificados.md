# Falha 03 — Certificado de cliente revogado

**Grupo:** 01 — Clínica Aurora  
**Integrantes:** Krystyan Douglas e Gabriel Siqueira  
**Data:** 07/12/2026

## 1. Hipótese

Avaliamos o bloqueio de uma credencial administrativa revogada e o intervalo até a rejeição observada. Nossa hipótese é que, após a emissão e aplicação de uma CRL atualizada no Nginx experimental, o certificado revogado seja recusado no acesso a `/admin`, enquanto um novo certificado válido seja aceito.

## 2. Ambiente e execução

Utilizamos o certificado de cliente `cliente-teste.clinica-aurora.lab`. Inicialmente, sua validação apresentou `client.crt: OK`. Registramos sua revogação no banco da CA intermediária experimental, geramos a CRL e utilizamos uma configuração Nginx isolada, [`nginx-revogada.conf`](nginx-revogada.conf), com autenticação de cliente e consulta à lista de revogação:

```nginx
ssl_client_certificate /etc/nginx/certs/ca-bundle.crt;
ssl_crl /etc/nginx/certs/ca-chain-revogada.crl;
ssl_verify_client optional;
ssl_verify_depth 2;
```

A área administrativa exige `$ssl_client_verify` igual a `SUCCESS`. O ambiente estável permaneceu separado.

## 3. Comandos de verificação e reprodução

As operações de emissão e revogação pertencem exclusivamente à CA experimental. A geração de uma CRL com a configuração da intermediária utiliza `openssl ca -config ca/intermediaria/openssl.cnf -gencrl`. Para uma nova revogação, a opção `-revoke` deve receber o certificado de cliente escolhido para aquele ensaio, não um certificado descartável diferente. Não é necessário revogar novamente a credencial já registrada.

Para conferir o material público do experimento, podemos executar os procedimentos abaixo:

```bash
DIR="caderno/falhas/03-cliente-revogado"
openssl crl -in "$DIR/intermediate-revogada.crl" -noout -text
openssl crl -in "$DIR/intermediate-atualizada.crl" -noout -issuer -lastupdate -nextupdate
openssl verify -purpose sslclient -crl_check_all \
  -CAfile ca/raiz/root-ca.crt -untrusted ca/intermediaria/intermediate-ca.crt \
  -CRLfile "$DIR/ca-chain-revogada.crl" cliente/certificados/client.crt
openssl verify -purpose sslclient -crl_check_all \
  -CAfile ca/raiz/root-ca.crt -untrusted ca/intermediaria/intermediate-ca.crt \
  -CRLfile "$DIR/ca-chain-revogada.crl" "$DIR/client-renovado.crt"
```

O reteste em rede requer uma instância Nginx isolada, as CRLs experimentais e os pares locais de certificados e chaves. Após aplicar a lista, a validação deve ser feita em uma nova conexão TLS.

## 4. Evidências e medição temporal

A validação do certificado antigo apresentou:

```text
error 23 at 0 depth lookup: certificate revoked
```

| Teste no Nginx experimental | Resultado observado |
|---|---|
| Sem certificado de cliente | HTTP 403 Forbidden |
| Com certificado revogado | HTTP 400 — The SSL certificate error |
| Com certificado renovado | HTTP 200 OK — Acesso administrativo autorizado |

### Medição de 07/12/2026 (UTC)

| Evento | Horário |
|---|---|
| Revogação | 22:30:54 |
| Geração da CRL | 22:31:11 |
| Inicialização do Nginx experimental | 22:52:26 |
| Primeira rejeição observada | 22:54:15 |

O intervalo entre revogação e rejeição observada foi de **23 minutos e 21 segundos**. A primeira CRL foi gerada 17 segundos após a revogação. O intervalo total inclui a preparação e a inicialização do ambiente, portanto não representa o tempo intrínseco do mecanismo de validação.

Arquivos de evidência: [`intermediate-revogada.crl`](intermediate-revogada.crl), emitida às 22:31:11 UTC; [`intermediate-atualizada.crl`](intermediate-atualizada.crl) e [`ca-chain-revogada.crl`](ca-chain-revogada.crl), cuja CRL intermediária registra emissão às 23:02:20 UTC. A lista combinada disponível corresponde a uma emissão posterior à primeira rejeição observada.

## 5. Correção e reteste

Mantivemos o certificado antigo revogado e emitimos uma nova credencial de cliente com nova chave privada. A CRL atualizada permaneceu aplicada ao ambiente experimental.

No OpenSSL, o certificado antigo apresentou erro 23 e [`client-renovado.crt`](client-renovado.crt) apresentou `OK`. No Nginx experimental, o certificado renovado obteve HTTP 200 em `/admin/`, com a mensagem `Acesso administrativo autorizado`.

## 6. Conclusão

Confirmamos que a revogação, a atualização da CRL e sua aplicação no Nginx impedem a utilização da credencial revogada. A emissão de uma nova credencial válida restabeleceu o acesso sem reabilitar o certificado anterior.
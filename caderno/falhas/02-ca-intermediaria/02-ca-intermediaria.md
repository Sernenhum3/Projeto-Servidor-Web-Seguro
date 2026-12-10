# Falha 02 — CA intermediária sem restrições adequadas

## 1. Hipótese

As extensões `basicConstraints` e `keyUsage` controlam, respectivamente, a profundidade permitida da hierarquia e as operações autorizadas para uma CA. Foram avaliados quatro cenários: ausência de `pathLen`, `keyUsage` contendo somente `cRLSign`, ausência completa de `keyUsage` e ausência simultânea de `pathLen` e `keyUsage`.

## 2. Ambiente experimental

Os testes utilizaram uma hierarquia de certificação separada das autoridades certificadoras originais do projeto. A CA raiz experimental permaneceu com `pathLen:2`; os certificados de teste foram assinados com a chave privada experimental correspondente. Nenhuma configuração ou certificado da CA principal foi substituído.

## 3. Cenários executados

### Cenário 1 — Intermediária sem pathLen

A intermediária foi emitida com `CA:TRUE`, sem `pathLen` e com `keyCertSign, cRLSign`. A cadeia com CA subordinada e certificado de servidor foi aceita.

Ao substituir essa intermediária por uma versão com `pathLen:0`, a tentativa de validar a CA subordinada falhou:

```text
error 25 at 2 depth lookup:
path length constraint exceeded.
```

Conclusão: sem `pathLen`, a intermediária não impõe um limite próprio de profundidade. Com `pathLen:0`, não é permitida uma CA subordinada abaixo dela. O limite `pathLen:2` da raiz continua sendo aplicado.

### Cenário 2 — keyUsage contendo somente cRLSign

Foi emitido um certificado intermediário com `CA:TRUE`, `pathLen:1` e `keyUsage` contendo somente `cRLSign`, sem `keyCertSign`.

Resultado registrado:

```text
error 32 at 2 depth lookup:
key usage does not include certificate signing.
```

Conclusão: a extensão está presente, mas não autoriza a assinatura de certificados. A validação rejeitou a cadeia.

### Cenário 3 — Ausência completa da extensão keyUsage

Foi emitida uma intermediária com `CA:TRUE` e `pathLen:0`, sem incluir a extensão `keyUsage`. A inspeção com OpenSSL mostrou `Basic Constraints`, sem apresentar `Key Usage`.

A validação direta da intermediária pela raiz retornou:

```text
intermediaria-sem-keyusage.crt: OK
```

Foi criada e validada a CSR do servidor. A intermediária, cuja chave privada correspondente foi reutilizada, assinou o certificado final `servidor-emitido-sem-keyusage.crt`. A validação da cadeia completa retornou:

```text
servidor-emitido-sem-keyusage.crt: OK
```

Conclusão: neste ensaio, a ausência da extensão `keyUsage` não impediu a validação da cadeia nem a emissão/validação do certificado final. Isso difere do cenário 2, em que a extensão existe, mas restringe o uso a `cRLSign`.

### Cenário 4 — Ausência simultânea de pathLen e keyUsage

Foi emitida uma nova versão do certificado da intermediária com `CA:TRUE`, sem `pathLen` e sem a extensão `keyUsage`. A inspeção confirmou que somente `Basic Constraints` estava presente entre essas duas extensões. A validação direta pela raiz retornou:

```text
intermediaria-sem-pathlen-sem-keyusage.crt: OK
```

Para testar a cadeia completa, foi montado o arquivo `cadeia-teste4-intermediarias.pem` com o certificado da CA subordinada e a nova versão do certificado intermediário. A CA subordinada e a nova versão da intermediária utilizam a mesma chave pública/identidade intermediária experimental; por isso foi possível verificar a assinatura da subordinada com a nova versão do certificado que contém as extensões ausentes.

Comando de validação executado:

```bash
openssl verify -verbose -show_chain \
  -CAfile "$DIR/root-teste.crt" \
  -untrusted "$DIR/cadeia-teste4-intermediarias.pem" \
  "$DIR/servidor-subordinado.crt"
```

Resultado:

```text
servidor-subordinado.crt: OK
Chain:
depth=0: portal.falha-lab.test (untrusted)
depth=1: CA Subordinada Experimental (untrusted)
depth=2: CA Intermediaria Sem pathLen - Teste (untrusted)
depth=3: CA Raiz Experimental
```

Conclusão: o OpenSSL aceitou a cadeia com a intermediária sem `pathLen` e sem `keyUsage`. A cadeia foi montada com a CA subordinada previamente emitida pela mesma chave experimental, usando a nova versão do certificado da intermediária durante a validação.

## 4. Comparação dos quatro cenários

| Cenário | Extensões da intermediária | Resultado observado |
|---|---|---|
| 1. Sem pathLen | `CA:TRUE`; `keyCertSign, cRLSign` | Cadeia com subordinada aceita; com `pathLen:0`, erro 25. |
| 2. keyUsage somente cRLSign | `CA:TRUE`; `pathLen:1`; `cRLSign` | Erro 32: sem autorização para assinar certificados. |
| 3. Sem keyUsage | `CA:TRUE`; `pathLen:0` | Intermediária e cadeia do servidor aceitas (`OK`). |
| 4. Sem pathLen e sem keyUsage | `CA:TRUE` | Intermediária e cadeia com CA subordinada aceitas (`OK`). |

## 5. Correção e reteste de controle

A configuração correta da intermediária do projeto mantém:

- `CA:TRUE`;
- `pathLen:0`;
- `keyCertSign`;
- `cRLSign`.

O certificado de controle `servidor-controle.crt`, emitido pela intermediária corrigida, foi validado:

```text
servidor-controle.crt: OK
```

A configuração corrigida limita a intermediária à emissão de certificados finais e mantém as permissões necessárias para assinar certificados e listas de revogação.

## 6. Conclusão geral

Os quatro cenários foram avaliados. A ausência de `pathLen` permitiu uma cadeia com CA subordinada; `keyUsage` contendo somente `cRLSign` impediu a validação da assinatura de certificados; a ausência completa de `keyUsage` não impediu as validações realizadas; e a ausência simultânea de `pathLen` e `keyUsage` também resultou em cadeia aceita pelo OpenSSL.

O experimento demonstra que ausência de uma extensão não equivale à presença de uma extensão restritiva. Para a CA intermediária do servidor estável, foram mantidos `pathLen:0`, `keyCertSign` e `cRLSign`.

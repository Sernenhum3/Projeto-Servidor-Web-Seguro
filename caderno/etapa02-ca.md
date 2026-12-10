# Falha 02 — CA intermediária sem restrições adequadas

**Grupo:** 01 — Clínica Aurora  
**Integrantes:** Krystyan Douglas e Gabriel Siqueira  
**Data:** 07/12/2026

## 1. Hipótese

Avaliamos a função de `pathLen` e `keyUsage` na validação de cadeias X.509. Nossa hipótese é que a ausência de `pathLen` permita uma cadeia com CA subordinada, respeitado o limite da raiz, e que a presença de `keyUsage` sem `keyCertSign` impeça a validação de uma cadeia assinada pela intermediária. Também investigamos se a ausência completa da extensão produz comportamento diferente da presença de uma extensão restritiva.

## 2. Ambiente experimental

Utilizamos uma hierarquia separada da PKI estável, com raiz experimental `root-teste.crt` e `pathLen:2`. Essa profundidade permite isolar o efeito do limite da intermediária. Os certificados de servidor utilizam a identidade `portal.falha-lab.test`. Mantivemos as chaves privadas no laboratório; os certificados públicos e arquivos de extensões estão nesta pasta.

## 3. Cenários, comandos e evidências

Todos os comandos de validação partem da raiz do repositório, no Git Bash:

```bash
DIR="caderno/falhas/02-ca-intermediaria"
```

### Cenário 1 — Ausência de pathLen

Utilizamos uma intermediária com `CA:TRUE` e `keyCertSign, cRLSign`, sem limite próprio de profundidade. Comparamos a cadeia com uma CA subordinada antes e depois de aplicar `pathLen:0`.

```bash
cat "$DIR/subordinada-sem-pathlen.crt" "$DIR/intermediaria-sem-pathlen.crt" > "$DIR/cadeia-teste1.pem"
openssl verify -verbose -show_chain -CAfile "$DIR/root-teste.crt" \
  -untrusted "$DIR/cadeia-teste1.pem" "$DIR/servidor-subordinado.crt"

cat "$DIR/subordinada-sem-pathlen.crt" "$DIR/intermediaria-com-pathlen.crt" > "$DIR/cadeia-teste1-limite.pem"
openssl verify -verbose -show_chain -CAfile "$DIR/root-teste.crt" \
  -untrusted "$DIR/cadeia-teste1-limite.pem" "$DIR/servidor-subordinado.crt"
```

Sem `pathLen`, obtivemos uma cadeia aceita. Com `pathLen:0`, registramos:

```text
error 25 at 2 depth lookup:
path length constraint exceeded.
```

### Cenário 2 — keyUsage somente cRLSign

Utilizamos [`intermediaria-keyusage-isolado.ext`](intermediaria-keyusage-isolado.ext), com `CA:TRUE`, `pathLen:1` e `keyUsage` limitado a `cRLSign`. Assim, isolamos o efeito da ausência de autorização para assinatura de certificados.

```bash
openssl x509 -in "$DIR/intermediaria-keyusage-isolado.crt" -noout -text | grep -E -A4 "Basic Constraints|Key Usage"
cat "$DIR/subordinada-sem-pathlen.crt" "$DIR/intermediaria-keyusage-isolado.crt" > "$DIR/cadeia-teste2.pem"
openssl verify -verbose -show_chain -CAfile "$DIR/root-teste.crt" \
  -untrusted "$DIR/cadeia-teste2.pem" "$DIR/servidor-subordinado.crt"
```

Resultado registrado:

```text
error 79 at 2 depth lookup: invalid CA certificate
error 32 at 2 depth lookup: key usage does not include certificate signing
```

### Cenário 3 — Ausência completa de keyUsage

Utilizamos uma intermediária com `CA:TRUE`, `pathLen:0` e sem a extensão `keyUsage`. A inspeção apresentou `CA:TRUE, pathlen:0`, sem `X509v3 Key Usage`.

```bash
openssl x509 -in "$DIR/intermediaria-sem-keyusage.crt" -noout -text | grep -E -A4 "Basic Constraints|Key Usage"
openssl verify -verbose -show_chain -CAfile "$DIR/root-teste.crt" \
  -untrusted "$DIR/intermediaria-sem-keyusage.crt" "$DIR/servidor-emitido-sem-keyusage.crt"
```

Resultado registrado: `servidor-emitido-sem-keyusage.crt: OK`. A cadeia contém o servidor final, a intermediária e a raiz experimental. A ausência da extensão não produziu a mesma rejeição do cenário 2.

### Cenário 4 — Ausência simultânea de pathLen e keyUsage

Utilizamos a intermediária com `CA:TRUE`, sem `pathLen` e sem `keyUsage`. Os certificados alternativos da intermediária possuem a mesma chave pública; a assinatura da subordinada foi realizada com a chave privada correspondente. Assim, pudemos comparar as restrições sem modificar essa assinatura.

```bash
openssl x509 -in "$DIR/intermediaria-sem-pathlen-sem-keyusage.crt" -noout -text | grep -E -A4 "Basic Constraints|Key Usage"
cat "$DIR/subordinada-sem-pathlen.crt" "$DIR/intermediaria-sem-pathlen-sem-keyusage.crt" > "$DIR/cadeia-teste4-intermediarias.pem"
openssl verify -verbose -show_chain -CAfile "$DIR/root-teste.crt" \
  -untrusted "$DIR/cadeia-teste4-intermediarias.pem" "$DIR/servidor-subordinado.crt"
```

Resultado registrado:

```text
servidor-subordinado.crt: OK
Chain:
depth=0: portal.falha-lab.test (untrusted)
depth=1: CA Subordinada Experimental (untrusted)
depth=2: CA Intermediaria Sem pathLen - Teste (untrusted)
depth=3: CA Raiz Experimental
```

## 4. Comparação dos resultados

| Cenário | Extensões avaliadas | Resultado no OpenSSL |
|---|---|---|
| 1 | Sem `pathLen`, com `keyCertSign, cRLSign` | Cadeia aceita; com limite zero, erro 25 |
| 2 | `pathLen:1`, somente `cRLSign` | Erros 79 e 32 |
| 3 | `pathLen:0`, sem `keyUsage` | Cadeia final aceita |
| 4 | Sem `pathLen` e sem `keyUsage` | Cadeia com subordinada aceita |

Os resultados correspondem à validação padrão do OpenSSL. A comparação entre implementações de clientes permanece uma verificação adicional: não atribuímos resultados a clientes que não foram registrados. O modo estrito do OpenSSL permite avaliar uma política de validação mais rigorosa, sem substituir a comparação com outro cliente.

## 5. Correção e reteste

Mantivemos a configuração estável da intermediária:

```ini
basicConstraints = critical, CA:TRUE, pathlen:0
keyUsage = critical, keyCertSign, cRLSign
```

O certificado de controle `servidor-controle.crt`, emitido pela intermediária corrigida, apresentou `OK`. O procedimento de verificação é:

```bash
openssl verify -verbose -show_chain -CAfile "$DIR/root-teste.crt" \
  -untrusted "$DIR/intermediaria-com-pathlen.crt" "$DIR/servidor-controle.crt"
```

Os pacotes PEM criados para as verificações contêm somente certificados públicos e podem ser removidos após os testes.

## 6. Conclusão

Confirmamos que `pathLen` restringe a profundidade de cadeias válidas e que `keyUsage`, quando presente, limita as operações autorizadas. A ausência de uma extensão não equivale à presença de uma extensão restritiva. Mantivemos as duas extensões na PKI estável, limitando a intermediária à emissão de certificados finais e à assinatura de CRLs.